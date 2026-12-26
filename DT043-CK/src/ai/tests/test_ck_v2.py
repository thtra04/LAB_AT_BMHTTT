"""Test cho vòng 2: NR đa số, tầng xác suất đuôi của V4 v2, kịch bản tấn công FL đã sửa, đánh giá AE+NR tại client."""
import numpy as np
import pytest

from nbaiot.ck_v2 import LEVELS, KitNETTail, TailTable, majority_k
from nbaiot.fl import aggregate, evaluate_client, poison_train
from nbaiot.novelty import FRESH_IDX, nr_decisions
from nbaiot.pipeline import DeviceData
from nbaiot.scaling import ZScaler


def test_majority_k_ignores_sparse_fresh_packets_but_catches_flood():
    k = majority_k(100)
    assert k == 50
    sparse = np.zeros(1000, bool)
    sparse[::14] = True                       # ~7% gói nguồn mới, dày hơn mọi cửa sổ benign đã thấy
    assert not nr_decisions(sparse, 100, k).any()
    assert nr_decisions(np.ones(200, bool), 100, k).all()
    with pytest.raises(ValueError):
        majority_k(0)


def test_tail_table_scores_rare_atom_and_out_of_range_higher():
    rng = np.random.default_rng(0)
    x = rng.normal(100, 5, (20000, 1)).astype(np.float32)
    x[:10] = 1.0                              # giá trị rời rạc hiếm (0,05%) nằm trong khoảng đã thấy
    t = TailTable().fit(x)
    common, rare, beyond = t(np.array([[100.0], [1.0], [1e6]], np.float32))[:, 0]
    assert common == 0 or common < -np.log(0.1)
    assert rare >= -np.log(1e-3) - 1e-6
    assert beyond >= rare
    assert t.n_values == 2 * (len(LEVELS) + 1)


def test_tail_table_calibrated_on_its_own_training_data():
    x = np.random.default_rng(1).normal(size=(50000, 3)).astype(np.float32)
    s = TailTable().fit(x)(x)
    for p in (1e-2, 1e-1):                    # hai phía → tối đa 2p dòng vượt mức p
        assert (s >= -np.log(p) - 1e-6).mean() <= 2 * p * 1.05


def test_one_sided_table_ignores_low_values():
    x = np.random.default_rng(2).normal(size=(5000, 2)).astype(np.float32)
    t = TailTable(two_sided=False).fit(x)
    assert (t(np.full((1, 2), -1e6, np.float32)) == 0).all()


def test_v4v2_counts_quantile_table_as_parameters_and_combines_groups():
    kn = KitNETTail([[0, 1], [2, 3], [4]])
    x = np.random.default_rng(3).normal(size=(500, 5)).astype(np.float32)
    kn.feat.fit(x)
    kn.rec.fit(np.abs(x[:, :3]))
    p = kn.params()
    assert p["total"] == p["ensemble"] + (len(LEVELS) + 1) * (2 * 5 + 3)
    g = np.array([[0.0, 3.0, 6.0]])
    assert kn.combine_groups(g, "max")[0] == 6 and kn.combine_groups(g, "mean")[0] == pytest.approx(3)


def _client(n=600, n_att=50):
    rng = np.random.default_rng(4)
    raw = rng.normal(50, 5, (n, 115))
    sc = ZScaler().fit(raw, device="d")
    flood = np.full((n_att * 10, 115), 50.0)
    flood[:, FRESH_IDX] = 1.0
    return DeviceData("d", sc.transform(raw[:300]), sc.transform(raw[300:]),
                      {"benign": sc.transform(rng.normal(50, 5, (400, 115))), "gafgyt/tcp": sc.transform(flood)}, {}, sc)


def test_replace_attack_replaces_global_model_exactly():
    g, honest, evil = [np.zeros(3)], [np.zeros(3)] * 8, [np.array([1.0, -2.0, 3.0])]
    sizes = [100] * 8 + [25]
    gamma = sum(sizes) / sizes[-1]
    boosted = [a + gamma * (b - a) for a, b in zip(g, evil)]
    out = aggregate([[h] for h in honest] + [boosted], sizes, "fedavg")[0]
    np.testing.assert_allclose(out, evil[0], rtol=1e-6)
    np.testing.assert_allclose(aggregate([[h] for h in honest] + [boosted], sizes, "median")[0], 0)


def test_volume_poison_uses_all_attack_rows():
    dd = _client()
    x = poison_train(dd, None, np.random.default_rng(0))
    assert len(x) == len(dd.train) + len(dd.test["gafgyt/tcp"])


def test_client_evaluation_with_nr_catches_flood_the_ae_misses():
    dd = _client()
    r = evaluate_client(dd, lambda x: np.zeros(len(x)), {"threshold": {"rule": "mean_std", "max_ws": 50}}, nr=True)
    assert r["window"]["recall_per_attack"]["gafgyt/tcp"] == 0
    assert r["window_nr"]["recall_per_attack"]["gafgyt/tcp"] == 1 and r["window_nr"]["fpr"] == 0
