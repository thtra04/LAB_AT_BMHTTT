"""Test cho vòng 2: bộ đệm dữ liệu, FL bằng NumPy (dòng ngẫu nhiên chung), hai kịch bản tấn công, dấu vân tay mã nguồn."""
import numpy as np
import pytest

from nbaiot import cache_v2
from nbaiot.ck_v2 import KitNETTail, code_hash
from nbaiot.config import load_config
from nbaiot.fl import aggregate
from nbaiot.fl_v2 import DataPoison, EvasionReplace, combine, train_fl
from nbaiot.npnet import DenseAE
from nbaiot.pipeline import DeviceData, load_split

CFG = {"train": {"lr": 3e-3, "batch_size": 64, "max_epochs": 5, "patience": 2}}


def _clients(k=5, d=12):
    out, mix = {}, np.random.default_rng(99).normal(size=(3, d))      # các client chung cấu trúc, khác mẫu
    for i in range(k):
        rng = np.random.default_rng(i)
        x = (rng.normal(size=(500, 3)) @ mix).astype(np.float32)
        att = (x[:200] + 40 * np.abs(rng.normal(size=d))).astype(np.float32)
        out[f"c{i}"] = DeviceData(f"c{i}", x[:300], x[300:400], {"benign": x[400:], "mirai/syn": att}, {}, None)
    return out


def test_cache_equals_load_split(tiny_processed, tmp_path, monkeypatch):
    monkeypatch.setattr(cache_v2, "CACHE", tmp_path / "cache")
    cfg = load_config(overrides={"paths": {"processed": str(tiny_processed / "processed")}, "split": {"purge_gap": 50}})
    a, b = load_split(cfg, "Fake_Device", 42), cache_v2.load(cfg, "Fake_Device")
    assert np.array_equal(a.train, b.train) and np.array_equal(a.opt, b.opt) and set(a.test) == set(b.test)
    assert all(np.array_equal(a.test[k], b.test[k]) for k in a.test)
    np.testing.assert_allclose(a.scaler.mean_, b.scaler.mean_)
    with pytest.raises(ValueError):
        cache_v2.build({**cfg, "normalization": "global"}, "Khac")


def test_combine_matches_round1_aggregate():
    rng = np.random.default_rng(0)
    ups, w = [rng.normal(size=40).astype(np.float32) for _ in range(9)], list(range(1, 10))
    for how in ("fedavg", "median", "trimmed"):
        np.testing.assert_allclose(combine(ups, w, how), aggregate([[u] for u in ups], w, how)[0], rtol=1e-6)
    with pytest.raises(ValueError):
        combine(ups, w, "mean")


def test_fl_is_deterministic_and_learns():
    a = train_fl(_clients(), CFG, 1, "fedavg", rounds=40, hidden=[6, 3])
    b = train_fl(_clients(), CFG, 1, "fedavg", rounds=40, hidden=[6, 3])
    assert np.array_equal(a[0].theta, b[0].theta)
    assert a[1][-1]["val_loss"] < 0.5 * a[1][0]["val_loss"]


def test_honest_clients_behave_identically_with_and_without_attacker():
    """Dòng ngẫu nhiên theo (seed, vòng, client): ở vòng 1 cập nhật của client trung thực không phụ thuộc kịch bản."""
    seen = {}
    for name in ("none", "evade"):
        cl, got = _clients(), []
        att = EvasionReplace(cl["c4"], CFG, hidden=[6, 3]) if name == "evade" else None
        import nbaiot.fl_v2 as F
        keep, F.combine = F.combine, lambda t, w, h, trim=1: (got.append([x.copy() for x in t]), keep(t, w, h, trim))[1]
        try:
            train_fl(cl, CFG, 3, "median", att, rounds=1, hidden=[6, 3])
        finally:
            F.combine = keep
        seen[name] = got[0]
    for i in range(4):
        assert np.array_equal(seen["none"][i], seen["evade"][i])
    assert not np.array_equal(seen["none"][4], seen["evade"][4])


def test_evasion_hides_attacks_under_fedavg_but_not_median():
    out = {}
    for how in ("fedavg", "median"):
        cl = _clients()
        net, *_ = train_fl(cl, CFG, 2, how, EvasionReplace(cl["c4"], CFG, hidden=[6, 3]), rounds=4, hidden=[6, 3])
        o = net.score(cl["c0"].opt)
        out[how] = (net.score(cl["c0"].test["mirai/syn"]) > o.mean() + o.std()).mean()
    assert out["fedavg"] < 0.5 < 0.95 < out["median"]


def test_data_poison_reports_true_sample_count():
    c = _clients()["c0"]
    p = DataPoison(c, CFG, hidden=[6, 3])
    theta, n = p.update(DenseAE([12, 6, 3, 6, 12], np.random.default_rng(0)).theta.copy(), {"c0": 300}, np.random.default_rng(1))
    assert n == len(p.x) == 300 + 200 and np.isfinite(theta).all()


def test_v4v2_flags_rare_value_that_reconstruction_misses():
    """Gói có mọi đặc trưng nằm TRONG dải benign nhưng ở giá trị hiếm phải có điểm cao hơn gói thường."""
    rng = np.random.default_rng(5)
    x = np.repeat(rng.normal(100, 5, (4000, 1)), 6, axis=1).astype(np.float32) + rng.normal(0, 0.1, (4000, 6)).astype(np.float32)
    x[:4] = 1.0
    kn = KitNETTail([[0, 1, 2], [3, 4, 5]])
    kn.fit(x[:3000], x[3000:], CFG["train"], rng)
    s = kn.score(x[3000:])
    assert kn.score(np.full((1, 6), 1.0, np.float32))[0] > s.mean() + s.std()
    np.testing.assert_allclose(kn.score(x[:50]), kn.score(x[:50], batch=7))
    with pytest.raises(ValueError):
        kn.score(x[:5], part="khac")


def test_code_hash_depends_on_config():
    assert code_hash({"a": 1}) == code_hash({"a": 1}) != code_hash({"a": 2})
