"""NumPy AE (vòng 2) phải cho cùng kết quả với Keras: suy luận, gradient và nhiều bước Adam liên tiếp."""
import numpy as np
import pytest

from nbaiot.models import build_autoencoder, count_params, layer_dims
from nbaiot.npnet import DenseAE, fit_early_stopping


def _data(n=512, d=20, seed=0):
    rng = np.random.default_rng(seed)
    return (rng.normal(size=(n, 4)) @ rng.normal(size=(4, d)) + 0.1 * rng.normal(size=(n, d))).astype(np.float32)


def test_npnet_matches_keras():
    keras = pytest.importorskip("keras")
    keras.utils.set_random_seed(0)
    x = _data()
    m = build_autoencoder(20, [12, 5])
    m.compile(optimizer=keras.optimizers.Adam(1e-3), loss="mse")
    net = DenseAE(layer_dims(20, [12, 5]), theta=np.concatenate([w.ravel() for w in m.get_weights()]))
    np.testing.assert_allclose(net.predict(x), m.predict(x, verbose=0), atol=1e-5)
    for i in range(0, 512, 64):                       # 8 bước Adam trên cùng các lô, không xáo trộn
        m.train_on_batch(x[i:i + 64], x[i:i + 64])
        net.mse_step(x[i:i + 64], 1e-3)
    np.testing.assert_allclose(net.theta, np.concatenate([w.ravel() for w in m.get_weights()]), atol=2e-5)


def test_gradient_matches_finite_difference():
    x = _data(16, 6, 1)
    net = DenseAE([6, 4, 6], np.random.default_rng(2))
    c = 2.0 / x.size
    net.backward(x, lambda r: (0.0, (r - x) * np.float32(c)))
    g, j, h = net.g.copy(), 5, 1e-2
    base = net.theta.copy()
    f = []
    for s in (h, -h):
        net.theta[:] = base
        net.theta[j] += s
        f.append(float(((net.predict(x) - x) ** 2).mean()))
    assert (f[0] - f[1]) / (2 * h) == pytest.approx(float(g[j]), abs=2e-3)


def test_param_count_and_learning():
    dims = layer_dims(20, [12, 5])
    net = DenseAE(dims, np.random.default_rng(3))
    assert net.size == count_params(dims)
    x = _data(2000)
    before = net.score(x).mean()
    info = fit_early_stopping(net, x[:1500], x[1500:], {"max_epochs": 30, "lr": 3e-3, "batch_size": 64, "patience": 5},
                              np.random.default_rng(4))
    assert info["best_val"] < 0.3 * before and net.score(x[1500:]).mean() == pytest.approx(info["best_val"])
