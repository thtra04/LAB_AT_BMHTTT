"""Vòng 2 của cuối kỳ: NR quy tắc đa số (CK1) và V4 v2 = KitNET-lite + tầng xác suất đuôi.

Quy trình, lý do từng thay đổi và những gì đã biết trước khi chạy: tailieu/docs/quy_trinh_vong2.md.
Kết quả ghi riêng (results/raw/CK1r2), không đụng tới kết quả vòng 1.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = "CK1r2"
CORE = ("data.py", "split.py", "scaling.py", "threshold.py", "metrics.py", "novelty.py", "models.py", "pipeline.py", "ck_v2.py")
LEVELS = (0.1, 0.03, 0.01, 0.003, 0.001)


def code_hash(cfg: dict, extra: tuple[str, ...] = ()) -> str:
    """Dấu vân tay mã nguồn + cấu hình, ghi vào mỗi kết quả để kiểm tra mọi lần chạy dùng CÙNG một phiên bản."""
    h = hashlib.sha256()
    for f in CORE + tuple(extra):
        h.update(f.encode() + (HERE / f).read_bytes().replace(b"\r\n", b"\n"))
    h.update(json.dumps(cfg, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8"))
    return h.hexdigest()[:16]


def majority_k(n: int) -> int:
    """Ngưỡng đếm NR vòng 2: cảnh báo khi ≥ nửa số gói trong cửa sổ đến từ IP nguồn chưa từng thấy.

    Vòng 1 lấy k* = (số cờ lớn nhất trên DSopt) + 1 = 2–7: cực trị của một mẫu hữu hạn thường thấp hơn cực trị của dữ
    liệu tương lai nên FPR vượt mức. Quy tắc đa số không có tham số phải dò, cùng nguyên tắc vote > ws/2 của Meidan.
    """
    if n < 1:
        raise ValueError("n phải ≥ 1")
    return max(1, n // 2)


# ----------------------------------------------------------------------------- V4 v2
class TailTable:
    """Độ hiếm −ln(xác suất đuôi) của từng cột, tra bằng bảng phân vị của benign DStrn (không có tham số học).

    Mức p đạt khi P(X ≤ x) ≤ p hoặc P(X ≥ x) ≤ p; ngoài khoảng đã thấy → −ln(1/(N+1)). Nguyên tử rời rạc (vd. weight = 1)
    được tính đúng khối lượng của nó, nên giá trị hiếm nằm TRONG khoảng benign vẫn có điểm cao – điều sai số tái tạo bỏ sót.
    """

    def __init__(self, two_sided: bool = True):
        self.two_sided = two_sided
        self.lo = self.hi = self.val = None

    @property
    def n_values(self) -> int:
        return (2 if self.two_sided else 1) * (len(LEVELS) + 1)

    def fit(self, x: np.ndarray) -> "TailTable":
        v = np.sort(np.asarray(x, np.float32), axis=0)
        n = len(v)
        k = [int(p * n) for p in LEVELS] + [0]
        self.lo, self.hi = v[k], v[[n - 1 - i for i in k]]
        self.val = np.array([-np.log(p) for p in LEVELS] + [np.log(n + 1)], np.float32)
        return self

    def __call__(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x, np.float32)
        out = np.zeros(x.shape, np.float32)
        for lo, hi, s in zip(self.lo, self.hi, self.val):          # mức sau hiếm hơn mức trước → ghi đè
            hit = x > hi
            if self.two_sided:
                hit |= x < lo
            out[hit] = s
        return out


class KitNETTail:
    """V4 v2. Mỗi nhóm đặc trưng g (nhóm như vòng 1) có một AE nhỏ; điểm nhóm = độ hiếm của RMSE tái tạo + độ hiếm trung
    bình của các đặc trưng trong nhóm; điểm gói tin = max theo nhóm. KHÔNG dùng NR."""

    def __init__(self, groups: list[list[int]], combine: str = "max"):
        self.groups, self.combine = groups, combine
        self.feat, self.rec, self.nets = TailTable(True), TailTable(False), []

    def fit(self, x_tr: np.ndarray, x_op: np.ndarray, train_cfg: dict, rng: np.random.Generator) -> dict:
        from .kitnet import hidden_size
        from .npnet import DenseAE, fit_early_stopping

        t0, ep = time.perf_counter(), []
        for g in self.groups:
            net = DenseAE([len(g), hidden_size(len(g)), len(g)], rng)
            ep.append(fit_early_stopping(net, np.ascontiguousarray(x_tr[:, g]), np.ascontiguousarray(x_op[:, g]),
                                         train_cfg, rng)["epochs_run"])
            self.nets.append(net)
        self.feat.fit(x_tr)
        self.rec.fit(self.rmse(x_tr))
        return {"train_time_s": time.perf_counter() - t0, "epochs_run": ep}

    def rmse(self, x: np.ndarray) -> np.ndarray:
        return np.stack([np.sqrt(n.score(np.ascontiguousarray(x[:, g]))) for n, g in zip(self.nets, self.groups)], axis=1)

    def combine_groups(self, g: np.ndarray, how: str | None = None) -> np.ndarray:
        how = how or self.combine
        if how not in ("max", "mean"):
            raise ValueError(f"cách gộp không hợp lệ: {how}")
        return g.max(axis=1) if how == "max" else g.mean(axis=1)

    def score(self, x: np.ndarray, part: str = "both", batch: int = 16384) -> np.ndarray:
        """part: 'both' (V4 v2) | 'rec' (chỉ AE) | 'tail' (chỉ độ hiếm đặc trưng); hai bản sau dùng cho ablation."""
        if part not in ("both", "rec", "tail"):
            raise ValueError(f"part không hợp lệ: {part}")
        out = []
        for i in range(0, len(x), batch):
            b = np.asarray(x[i:i + batch])
            s = np.zeros((len(b), len(self.groups)), np.float64)
            if part != "tail":
                s += self.rec(self.rmse(b))
            if part != "rec":
                t = self.feat(b)
                s += np.stack([t[:, g].mean(axis=1) for g in self.groups], axis=1)
            out.append(self.combine_groups(s))
        return np.concatenate(out)

    def params(self) -> dict:
        """Đếm cả bảng phân vị như tham số (chặt hơn cách chỉ đếm trọng số)."""
        from .kitnet import count_params

        ens = count_params(self.groups)["ensemble"]
        tab = self.feat.n_values * sum(len(g) for g in self.groups) + self.rec.n_values * len(self.groups)
        return {"ensemble": ens, "tables": tab, "total": ens + tab, "n_groups": len(self.groups)}


# ----------------------------------------------------------------------------- một lần chạy CK1 vòng 2
def run_ck1_r2(cfg: dict, device: str, seed: int) -> dict:
    """V1 (huấn luyện lại đúng như vòng 1, fp32 + int8) ± NR đa số, và V4 v2. Ghi results/raw/CK1r2/<thiết bị>/seed=<s>."""
    import platform

    from . import cache_v2
    from .ck_flood import _cfg_model, _eval_base, _slim
    from .config import ROOT
    from .kitnet import feature_groups
    from .models import count_params, layer_dims
    from .novelty import (FRESH_COL, FRESH_IDX, FRESH_THR, aligned_decisions, calibrate_k, evaluate_decisions, fresh_flags,
                          fresh_threshold_scaled)
    from .pipeline import decide, git_commit, make_and_train
    from .quantize import TFLiteRunner, to_tflite
    from .seed import set_seed

    t_start = time.time()
    version = code_hash(cfg, ("ck_flood.py", "kitnet.py", "npnet.py", "cache_v2.py", "quantize.py"))
    n = int(cfg["ck1"]["n"])
    dd = cache_v2.load(cfg, device)
    test = {s: np.asarray(v) for s, v in dd.test.items()}
    thr_f = fresh_threshold_scaled(dd.scaler)
    fr_opt = fresh_flags(dd.opt, thr_f)
    fr = {s: fresh_flags(v, thr_f) for s, v in test.items()}
    k, (k1, _) = majority_k(n), calibrate_k(fr_opt, n)
    res, models = {}, {}

    # V1: cùng seed, cùng thứ tự RNG như vòng 1 → tái lập đúng model
    set_seed(seed, cfg.get("threads"))
    scorer, model, tinfo = make_and_train(_cfg_model(cfg, kind="ae", hidden=[32, 8]), dd.train, dd.opt, seed)
    opt_s, test_s = scorer(dd.opt), {s: scorer(v) for s, v in test.items()}
    thr, ws, _ = decide(cfg, opt_s)
    _eval_base("V1", opt_s, test_s, thr, ws, fr, n, k, res)
    models["V1"] = {"params": count_params(layer_dims(dd.train.shape[1], [32, 8])), "epochs_run": tinfo["epochs_run"]}

    blob = to_tflite(model, "int8", rep_data=dd.train, seed=seed)
    runner = TFLiteRunner(blob, num_threads=cfg.get("threads", 1))
    q_opt, q_test = runner.mse(dd.opt), {s: runner.mse(v) for s, v in test.items()}
    qthr, qws, _ = decide(cfg, q_opt)
    _eval_base("V1int8", q_opt, q_test, qthr, qws, fr, n, k, res)
    models["V1int8"] = {**models["V1"], "size_bytes": len(blob)}
    # V3 với k* của vòng 1: chỉ để kiểm tra đã tái lập đúng kết quả vòng 1
    grid = max(qws, n)
    res["V3@k_vong1"] = {"k": k1, **_slim(evaluate_decisions(
        {s: aligned_decisions(v > qthr, qws, fr[s], n, k1, "or", grid=grid) for s, v in q_test.items()}, offset=grid - 1))}
    res["NR"] = {"n": n, "k": k, **_slim(evaluate_decisions(
        {s: aligned_decisions(None, 1, fr[s], n, k, "nr", grid=n) for s in test}, offset=n - 1))}

    kn = KitNETTail(feature_groups(dd.train, int(cfg["ck1"]["kitnet_m"])), cfg["ck1"]["v4_combine"])
    info = kn.fit(dd.train, dd.opt, cfg["train"], np.random.default_rng([seed, 4]))
    for part, name in (("both", "V4v2"), ("rec", "V4v2_rec"), ("tail", "V4v2_tail")):
        o, t = kn.score(dd.opt, part), {s: kn.score(v, part) for s, v in test.items()}
        vthr, vws, _ = decide(cfg, o)
        _eval_base(name, o, t, vthr, vws, fr, n, k, res)
    p = kn.params()
    models["V4v2"] = {**info, "params": p["total"], "params_detail": p, "groups": kn.groups}

    if seed == cfg.get("save_scores_seed"):
        mdir = ROOT / cfg["paths"]["models"] / EXP / device
        mdir.mkdir(parents=True, exist_ok=True)
        (mdir / "v1_int8.tflite").write_bytes(blob)
        dd.scaler.save(mdir / "scaler.json")
        (mdir / "v3_meta.json").write_text(json.dumps({
            "device": device, "model": "V1 int8 + NR (vòng 2, k = n/2)", "thr": qthr, "ws": qws,
            "nr": {"col": FRESH_COL, "col_index": FRESH_IDX, "raw_thr": FRESH_THR, "n": n, "k": k}}, indent=1), encoding="utf-8")
        sdir = ROOT / cfg["paths"]["scores"] / EXP / device
        sdir.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(sdir / f"seed{seed}.npz", opt=q_opt.astype(np.float32), opt_fresh=fr_opt,
                            **{s.replace("/", "__"): v.astype(np.float32) for s, v in q_test.items()},
                            **{"fresh__" + s.replace("/", "__"): f for s, f in fr.items()})

    payload = {"exp": EXP, "device": device, "seed": seed, "git": git_commit(), "code_hash": version,
               "python": platform.python_version(), "started": t_start, "wall_s": time.time() - t_start, "data": dd.info,
               "nr": {"col": FRESH_COL, "raw_thr": FRESH_THR, "thr_scaled": thr_f, "n": n, "k": k, "k_vong1": k1},
               "models": models, "result": res}
    out = ROOT / cfg["paths"]["results"] / EXP / device / f"seed={seed}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return payload