"""CK1 – một lần chạy (thiết bị × seed): B0, V1 (fp32 + int8), IF, V4 KitNET-lite (fp32 + int8),
mỗi bộ phát hiện đánh giá một mình và ghép với bộ đếm độ mới nguồn (NR). Mọi tham số chọn trên benign DSopt.
"""
from __future__ import annotations

import json
import platform
import time
from pathlib import Path

import numpy as np

from .config import ROOT
from .metrics import evaluate_segments
from .models import count_params, layer_dims
from .novelty import (DEFAULT_N, FRESH_COL, FRESH_IDX, FRESH_THR, aligned_decisions, calibrate_k, evaluate_decisions,
                      fresh_flags, fresh_threshold_scaled)
from .pipeline import decide, git_commit, load_split, make_and_train

ABLATION_N = (20, 50, 100, 200, 500)
SUMMARY_KEYS = ("tpr", "fpr", "macro_f1", "f1_attack", "f1_balanced", "mcc", "balanced_acc", "accuracy",
                "tp", "fp", "tn", "fn", "recall_per_attack", "detect_delay_samples_mean", "undetected_attacks")


def _slim(r: dict) -> dict:
    return {k: r[k] for k in SUMMARY_KEYS if k in r}


def _cfg_model(cfg: dict, **model) -> dict:
    return {**cfg, "model": {**cfg["model"], **model}}


def _eval_base(name: str, opt_s: np.ndarray, test_s: dict, thr: float, ws: int, fr_test: dict, n: int, k: int,
               out: dict) -> None:
    """Ghi kết quả của bộ phát hiện `name` một mình và `name+NR` trên cùng lưới L = max(ws, n)."""
    L = max(ws, n)
    flags = {s: v > thr for s, v in test_s.items()}
    att = [s for s in test_s if s != "benign"]
    # độ trễ phát hiện kiểu luồng (từ gói đầu tiên của đợt tấn công, cửa sổ chưa đầy vẫn được quyết định)
    d_ae = {s: stream_delay_ae(flags[s], ws) for s in att}
    d_nr = {s: stream_delay_nr(fr_test[s], n, k) for s in att}
    for mode, label in (("ae", name), ("or", f"{name}+NR")):
        dec = {s: aligned_decisions(flags[s], ws, fr_test[s], n, k, mode, grid=L) for s in test_s}
        r = _slim(evaluate_decisions(dec, offset=L - 1))
        dl = {s: (d_ae[s] if mode == "ae" else np.nanmin([d_ae[s], d_nr[s]])) for s in att}
        r["stream_delay_per_attack"] = {s: (None if np.isnan(v) else float(v)) for s, v in dl.items()}
        out[label] = {"thr": thr, "ws": ws, "grid": L, **r}


def stream_delay_ae(flags: np.ndarray, ws: int) -> float:
    from .threshold import first_detection

    d = first_detection(flags, ws)
    return float("nan") if d is None else float(d)


def stream_delay_nr(fresh: np.ndarray, n: int, k: int) -> float:
    """Số gói tới cảnh báo NR đầu tiên (đếm trên min(t+1, n) gói gần nhất)."""
    f = np.asarray(fresh, dtype=np.int64)
    c = np.concatenate([[0], np.cumsum(f)])
    t = np.arange(1, len(f) + 1)
    cnt = c[t] - c[np.maximum(t - n, 0)]
    idx = np.flatnonzero(cnt >= k)
    return float(idx[0] + 1) if idx.size else float("nan")


def run_ck1(cfg: dict, device: str, seed: int, save: bool | None = None) -> dict:
    from .quantize import TFLiteRunner, to_tflite
    from .seed import set_seed

    t_start = time.time()
    ck = cfg.get("ck1", {})
    n0 = int(ck.get("n", DEFAULT_N))
    save = (seed == cfg.get("save_scores_seed")) if save is None else save
    set_seed(seed, cfg.get("threads"))
    dd = load_split(cfg, device, seed)

    # ---------------------------------------------------------------- NR: cờ nguồn mới + k*
    thr_f = fresh_threshold_scaled(dd.scaler)
    fr_tr = fresh_flags(dd.train, thr_f)
    fr_opt = fresh_flags(dd.opt, thr_f)
    fr_test = {s: fresh_flags(v, thr_f) for s, v in dd.test.items()}
    k0, nr_opt_fpr = calibrate_k(fr_opt, n0)
    nr = {"col": FRESH_COL, "raw_thr": FRESH_THR, "thr_scaled": thr_f, "n": n0, "k": k0, "opt_fpr": nr_opt_fpr,
          "fresh_rate": {"train": float(fr_tr.mean()), "opt": float(fr_opt.mean()),
                         **{s: float(v.mean()) for s, v in fr_test.items()}}}

    res: dict = {}
    models: dict = {}
    mdir = ROOT / cfg["paths"]["models"] / "CK1" / device

    # ---------------------------------------------------------------- B0, V1, IF
    for name, mcfg in (("B0", _cfg_model(cfg, kind="ae", hidden="meidan")),
                       ("V1", _cfg_model(cfg, kind="ae", hidden=[32, 8])),
                       ("IF", _cfg_model(cfg, kind="iforest"))):
        set_seed(seed, cfg.get("threads"))   # cùng trạng thái RNG như lần chạy giữa kỳ → tái lập đúng model
        scorer, model, tinfo = make_and_train(mcfg, dd.train, dd.opt, seed)
        t0 = time.perf_counter()
        opt_s = scorer(dd.opt)
        test_s = {s: scorer(v) for s, v in dd.test.items()}
        score_s = time.perf_counter() - t0
        thr, ws, _ = decide(cfg, opt_s)
        _eval_base(name, opt_s, test_s, thr, ws, fr_test, n0, k0, res)
        meta = {"train_time_s": tinfo["train_time_s"], "score_time_s": score_s,
                "epochs_run": tinfo.get("epochs_run")}
        if mcfg["model"]["kind"] == "ae":
            dims = layer_dims(dd.train.shape[1], mcfg["model"]["hidden"])
            meta |= {"params": count_params(dims), "dims": dims}
        models[name] = meta
        if name == "V1":
            # kiểm tra tái lập: cùng cách đánh giá giữa kỳ (lưới ws riêng) phải trùng kết quả E4_light
            res["V1@midterm_grid"] = {"thr": thr, "ws": ws, **_slim(evaluate_segments(test_s, thr, ws))}
            blob = to_tflite(model, "int8", rep_data=dd.train, seed=seed)
            runner = TFLiteRunner(blob, num_threads=cfg.get("threads", 1))
            q_opt = runner.mse(dd.opt)
            q_test = {s: runner.mse(v) for s, v in dd.test.items()}
            qthr, qws, _ = decide(cfg, q_opt)
            _eval_base("V1int8", q_opt, q_test, qthr, qws, fr_test, n0, k0, res)
            models["V1int8"] = {**meta, "size_bytes": len(blob)}
            # ablation cửa sổ NR (chỉ để báo cáo độ nhạy; n mặc định chốt trước = 100)
            abl = []
            for n in ABLATION_N:
                k, ofpr = calibrate_k(fr_opt, n)
                L = max(qws, n)
                fl = {s: v > qthr for s, v in q_test.items()}
                for mode in ("nr", "or"):
                    dec = {s: aligned_decisions(fl[s], qws, fr_test[s], n, k, mode, grid=L) for s in q_test}
                    r = evaluate_decisions(dec, offset=L - 1)
                    abl.append({"n": n, "k": k, "opt_fpr": ofpr, "mode": mode,
                                **{x: r[x] for x in ("tpr", "fpr", "macro_f1", "f1_balanced", "mcc",
                                                     "detect_delay_samples_mean")},
                                "recall_tcp": r["recall_per_attack"].get("gafgyt/tcp"),
                                "recall_udp": r["recall_per_attack"].get("gafgyt/udp")})
            res["ablation_n"] = abl
            if save:
                mdir.mkdir(parents=True, exist_ok=True)
                (mdir / "v1_int8.tflite").write_bytes(blob)
                dd.scaler.save(mdir / "scaler.json")
                (mdir / "v3_meta.json").write_text(json.dumps({
                    "device": device, "model": "V1 int8 + NR", "thr": qthr, "ws": qws,
                    "nr": {"col": FRESH_COL, "col_index": FRESH_IDX, "raw_thr": FRESH_THR, "n": n0, "k": k0}},
                    indent=1), encoding="utf-8")
                sdir = ROOT / cfg["paths"]["scores"] / "CK1" / device
                sdir.mkdir(parents=True, exist_ok=True)
                np.savez_compressed(sdir / f"seed{seed}.npz", opt=q_opt.astype(np.float32),
                                    opt_fresh=fr_opt,
                                    **{s.replace("/", "__"): v.astype(np.float32) for s, v in q_test.items()},
                                    **{"fresh__" + s.replace("/", "__"): fr_test[s] for s in fr_test})
        del model

    # ---------------------------------------------------------------- NR một mình (lưới L = n)
    dec = {s: aligned_decisions(None, 1, fr_test[s], n0, k0, "nr", grid=n0) for s in dd.test}
    res["NR"] = {"n": n0, "k": k0, "grid": n0, **_slim(evaluate_decisions(dec, offset=n0 - 1))}

    # ---------------------------------------------------------------- V4 KitNET-lite (không dùng NR khi so với V1)
    from .kitnet import KitNETLite, count_params as kn_params, feature_groups

    m = int(ck.get("kitnet_m", 10))
    groups = feature_groups(dd.train, m)
    kn = KitNETLite(groups)
    set_seed(seed, cfg.get("threads"))
    kinfo = kn.fit(dd.train, dd.opt, cfg["train"])
    t0 = time.perf_counter()
    k_opt = kn.score(dd.opt)
    k_test = {s: kn.score(v) for s, v in dd.test.items()}
    k_score_s = time.perf_counter() - t0
    thr, ws, _ = decide(cfg, k_opt)
    _eval_base("V4", k_opt, k_test, thr, ws, fr_test, n0, k0, res)
    models["V4"] = {**kinfo, "score_time_s": k_score_s, "groups": groups, "params": kn_params(groups)["total"],
                    "params_detail": kn_params(groups)}
    blob = to_tflite(kn.ensemble, "int8", rep_data=kn.permute(dd.train), seed=seed)
    runner = TFLiteRunner(blob, num_threads=cfg.get("threads", 1))
    q_opt = kn.score(dd.opt, runner)
    q_test = {s: kn.score(v, runner) for s, v in dd.test.items()}
    qthr, qws, _ = decide(cfg, q_opt)
    _eval_base("V4int8", q_opt, q_test, qthr, qws, fr_test, n0, k0, res)
    models["V4int8"] = {"size_bytes": len(blob), "output_layer_bytes": 4 * kn_params(groups)["output"]}
    if save:
        mdir.mkdir(parents=True, exist_ok=True)
        (mdir / "v4_ensemble_int8.tflite").write_bytes(blob)
        (mdir / "v4_meta.json").write_text(json.dumps({"groups": groups, "thr": qthr, "ws": qws,
                                                       "output": kn.out.to_dict()}), encoding="utf-8")

    payload = {"exp": "CK1", "device": device, "seed": seed, "git": git_commit(),
               "python": platform.python_version(), "started": t_start, "wall_s": time.time() - t_start,
               "data": dd.info, "nr": nr, "models": models, "result": res}
    out = ROOT / cfg["paths"]["results"] / "CK1" / device / f"seed={seed}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False, default=float),
                                      encoding="utf-8")
    return payload
