"""Kiểm thử phần nâng cấp cuối kỳ: NR (CK1), KitNET-lite (CK1), gộp FL (CK3), mô phỏng MTD vòng kín (CK2)."""
from __future__ import annotations

import numpy as np
import pytest

from nbaiot import novelty as NV
from nbaiot.data import COLUMNS
from nbaiot.fl import aggregate
from nbaiot.kitnet import count_params, feature_groups
from nbaiot.scaling import ZScaler
from nbaiot.threshold import window_votes


# ----------------------------------------------------------------------------- NR
def test_fresh_col_is_source_ip_weight():
    assert COLUMNS[NV.FRESH_IDX] == "H_L0.01_weight"


def test_fresh_threshold_scaled_equivalent_to_raw():
    rng = np.random.default_rng(0)
    raw = rng.uniform(0.5, 30, size=(500, 115))
    sc = ZScaler().fit(raw)
    flags_scaled = NV.fresh_flags(sc.transform(raw), NV.fresh_threshold_scaled(sc))
    assert np.array_equal(flags_scaled, raw[:, NV.FRESH_IDX] < NV.FRESH_THR)


def test_window_counts_match_naive():
    rng = np.random.default_rng(1)
    f = rng.random(300) < 0.2
    n = 17
    naive = np.array([f[i:i + n].sum() for i in range(len(f) - n + 1)])
    assert np.array_equal(NV.window_counts(f, n), naive)
    assert NV.window_counts(f[:5], n).tolist() == [int(f[:5].sum())]   # segment ngắn → 1 giá trị


def test_calibrate_k_zero_fpr_on_opt_and_capped():
    rng = np.random.default_rng(2)
    opt = rng.random(5000) < 0.01
    k, fpr = NV.calibrate_k(opt, 100)
    assert fpr == 0.0 and (NV.window_counts(opt, 100) < k).all()
    k2, fpr2 = NV.calibrate_k(np.ones(500, bool), 100)   # benign toàn cờ → bị giới hạn n/2
    assert k2 == 50 and fpr2 == 1.0


def test_nr_detects_flood_and_not_benign():
    rng = np.random.default_rng(3)
    benign = rng.random(10_000) < 0.002
    k, _ = NV.calibrate_k(benign[:5000], 100)
    flood = rng.random(5000) < 0.99
    assert NV.nr_decisions(flood, 100, k).mean() > 0.99
    assert NV.nr_decisions(benign[5000:], 100, k).mean() < 0.01


def test_aligned_decisions_or_and_grid():
    ae = np.zeros(400, bool)
    ae[200:300] = True                     # AE thấy một đoạn
    fr = np.zeros(400, bool)
    fr[350:] = True                        # NR thấy đoạn cuối
    d_ae = NV.aligned_decisions(ae, 10, fr, 20, 5, "ae")
    d_nr = NV.aligned_decisions(ae, 10, fr, 20, 5, "nr")
    d_or = NV.aligned_decisions(ae, 10, fr, 20, 5, "or")
    assert len(d_ae) == len(d_nr) == len(d_or) == 400 - 20 + 1
    assert np.array_equal(d_or, d_ae | d_nr)
    # phần AE trên lưới chung trùng với window_votes cắt bớt
    assert np.array_equal(d_ae, window_votes(ae, 10)[10:])


def test_aligned_decisions_errors():
    with pytest.raises(ValueError):
        NV.aligned_decisions(np.zeros(10, bool), 3, np.zeros(9, bool), 5, 2, "or")
    with pytest.raises(ValueError):
        NV.aligned_decisions(np.zeros(10, bool), 3, np.zeros(10, bool), 5, 2, "xor")
    with pytest.raises(ValueError):
        NV.window_counts(np.zeros(10, bool), 0)


def test_evaluate_decisions_counts_and_delay():
    r = NV.evaluate_decisions({"benign": np.array([0, 0, 1, 0], bool),
                               "mirai/syn": np.array([0, 1, 1, 1], bool),
                               "gafgyt/tcp": np.zeros(3, bool)}, offset=9)
    assert (r["tp"], r["fp"], r["tn"], r["fn"]) == (3, 1, 3, 4)
    assert r["recall_per_attack"]["gafgyt/tcp"] == 0.0
    assert r["undetected_attacks"] == 1
    assert r["detect_delay_samples_mean"] == 11.0          # vị trí 1 + offset 9 + 1


# ----------------------------------------------------------------------------- KitNET-lite
def test_feature_groups_partition_and_size():
    rng = np.random.default_rng(4)
    base = rng.normal(size=(800, 6))
    x = np.hstack([base[:, [i % 6]] + 0.01 * rng.normal(size=(800, 1)) for i in range(40)]
                  + [np.ones((800, 3))])            # có cột hằng
    g = feature_groups(x, m=7)
    flat = sorted(c for grp in g for c in grp)
    assert flat == list(range(43))
    assert max(len(grp) for grp in g) <= 7
    p = count_params(g)
    assert p["total"] == p["ensemble"] + p["output"] and p["n_groups"] == len(g)


def test_feature_groups_correlated_together():
    rng = np.random.default_rng(5)
    a, b = rng.normal(size=(1000, 1)), rng.normal(size=(1000, 1))
    x = np.hstack([a, a * 2 + 1e-3 * rng.normal(size=(1000, 1)), b, -b, a + 1e-3])
    g = feature_groups(x, m=3)
    gi = {c: i for i, grp in enumerate(g) for c in grp}
    assert gi[0] == gi[1] == gi[4] and gi[2] == gi[3] and gi[0] != gi[2]


def test_kitnet_ensemble_shapes():
    pytest.importorskip("keras")
    from nbaiot.kitnet import KitNETLite

    rng = np.random.default_rng(6)
    x = rng.normal(size=(600, 20)).astype(np.float32)
    kn = KitNETLite(feature_groups(x, m=5))
    kn.fit(x[:400], x[400:], {"lr": 1e-2, "batch_size": 64, "max_epochs": 3, "patience": 2})
    s = kn.score(x[:50])
    assert s.shape == (50,) and np.isfinite(s).all()
    assert kn.ensemble.count_params() == count_params(kn.groups)["ensemble"]


# ----------------------------------------------------------------------------- FL
def test_aggregate_fedavg_median_trimmed():
    ups = [[np.full((2, 2), v, np.float32), np.array([v], np.float32)] for v in (1.0, 2.0, 3.0, 100.0)]
    fa = aggregate(ups, [1, 1, 1, 1], "fedavg")
    assert np.allclose(fa[0], 26.5)
    assert np.allclose(aggregate(ups, [1, 1, 1, 1], "median")[0], 2.5)
    assert np.allclose(aggregate(ups, [1, 1, 1, 1], "trimmed", trim=1)[1], 2.5)
    assert np.allclose(aggregate(ups, [3, 1, 0, 0], "fedavg")[0], 1.25)   # trọng số theo số mẫu


def test_aggregate_robust_to_one_outlier():
    rng = np.random.default_rng(7)
    honest = [[rng.normal(0, 0.01, (5,)).astype(np.float32)] for _ in range(8)]
    bad = [[np.full(5, 1e3, np.float32)]]
    assert np.abs(aggregate(honest + bad, [1] * 9, "median")[0]).max() < 0.1
    assert np.abs(aggregate(honest + bad, [1] * 9, "trimmed")[0]).max() < 0.1
    assert np.abs(aggregate(honest + bad, [1] * 9, "fedavg")[0]).max() > 50


def test_aggregate_errors():
    with pytest.raises(ValueError):
        aggregate([], [], "fedavg")
    with pytest.raises(ValueError):
        aggregate([[np.zeros(2)], [np.zeros(2), np.zeros(1)]], [1, 1], "fedavg")
    with pytest.raises(ValueError):
        aggregate([[np.zeros(2)]] * 2, [1, 1], "trimmed", trim=1)
    with pytest.raises(ValueError):
        aggregate([[np.zeros(2)]] * 2, [1, 1], "mean")


def test_optimizer_reset_keeps_learning_rate_and_model_learns():
    """Hồi quy: lần đầu reset gán 0 cho mọi biến optimizer (kể cả learning_rate) → FL không học gì."""
    keras = pytest.importorskip("keras")
    from nbaiot.fl import optimizer_resetter

    keras.utils.set_random_seed(0)
    m = keras.Sequential([keras.Input((6,)), keras.layers.Dense(3), keras.layers.Dense(6)])
    m.compile(keras.optimizers.Adam(1e-2), "mse")
    reset = optimizer_resetter(m)
    x = np.random.default_rng(0).normal(size=(256, 6)).astype("float32")
    loss0 = float(m.evaluate(x, x, verbose=0))
    for _ in range(3):
        reset()
        m.fit(x, x, epochs=2, batch_size=32, verbose=0)
    reset()
    lr = [float(v.numpy()) for v in m.optimizer.variables if "learning_rate" in v.path]
    assert lr == [pytest.approx(1e-2)]
    assert int(m.optimizer.iterations.numpy()) == 0
    assert float(m.evaluate(x, x, verbose=0)) < 0.9 * loss0


# ----------------------------------------------------------------------------- MTD vòng kín
def _streams(miss_tcp: bool):
    from nbaiot.mtd.emulation import VM_DEVICE, DeviceStreams

    rng = np.random.default_rng(8)
    out = {}
    for d in VM_DEVICE.values():
        n = 20_000
        ae = {"benign": np.zeros(n, bool), "opt": np.zeros(5000, bool),
              "mirai/syn": rng.random(n) < 0.98, "gafgyt/tcp": rng.random(n) < (0.0 if miss_tcp else 0.98),
              "gafgyt/udp": rng.random(n) < (0.0 if miss_tcp else 0.98)}
        fr = {"benign": rng.random(n) < 0.001, "opt": rng.random(5000) < 0.001,
              "mirai/syn": np.zeros(n, bool), "gafgyt/tcp": np.ones(n, bool), "gafgyt/udp": np.ones(n, bool)}
        ds = DeviceStreams(ae, fr, ws=20, n=100, k=5)
        ds.confirm = {"V1": 1, "V3": 1}
        out[d] = ds
    return out


def test_detector_streaming_matches_batch():
    from nbaiot.mtd.emulation import DeviceStreams, Detector

    rng = np.random.default_rng(9)
    ae = rng.random(3000) < 0.4
    ds = DeviceStreams({"benign": ae}, {"benign": np.zeros(3000, bool)}, ws=15, n=50, k=10)
    det = Detector(ds, use_nr=False)
    step_alarm = [det.step(ae[i:i + 100], np.zeros(100, bool)) for i in range(0, 3000, 100)]
    v = window_votes(ae, 15)          # vị trí cuối cửa sổ: 14 … 2999
    pos = np.flatnonzero(v) + 14
    expect = [bool(((pos >= i) & (pos < i + 100)).any()) for i in range(0, 3000, 100)]
    assert step_alarm == expect


def test_episode_none_vs_event_and_evasive_gap():
    from nbaiot.mtd.emulation import EmuConfig, Policy, run_episode

    cfg = EmuConfig(horizon=300, lam=0.08)
    st = _streams(miss_tcp=True)
    asr = {}
    for pol in (Policy("none"), Policy("event V1", detector="V1"), Policy("event V3", detector="V3")):
        res = [run_episode(st, pol, cfg, np.random.default_rng([1, i]), "evasive") for i in range(30)]
        asr[pol.name] = np.mean([r["success"] for r in res])
        if pol.name == "none":
            assert all(r["moves"] == 0 for r in res)
    # kẻ tấn công né tránh: V1 mù tcp/udp ≈ không MTD; V3 (có NR) chặn được phần lớn
    assert asr["none"] > 0.8 and asr["event V1"] > 0.8 and asr["event V3"] < asr["event V1"] - 0.3


def test_episode_time_based_counts_moves():
    from nbaiot.mtd.emulation import EmuConfig, Policy, run_episode

    cfg = EmuConfig(horizon=100, lam=0.0)          # kẻ tấn công không tiến → chạy đủ horizon
    r = run_episode(_streams(False), Policy("time T=10", period=10), cfg, np.random.default_rng(0))
    assert not r["success"] and r["time_moves"] == 10 and r["wasted_moves"] == 10 and r["event_moves"] == 0


def test_shuffle_only_long_run_keeps_physical_hosts():
    """Hồi quy: shuffle liên tục không được làm host trống 'biến mất' (trước đây mọi VM dồn về 1 host → lỗi high <= 0)."""
    from nbaiot.mtd import tharm as T
    from nbaiot.mtd.emulation import EmuConfig, Policy, run_episode

    cfg = EmuConfig(horizon=400, lam=0.0)
    pol = Policy("time T=1 [S]", period=1, technique="S")
    for i in range(5):
        r = run_episode(_streams(False), pol, cfg, np.random.default_rng([3, i]))
        assert r["time_moves"] == 400
    assert len(set(T.HOSTS.values())) == 4
