"""Vòng 2 – chạy các ma trận chính thức, mỗi lần chạy một subprocess, bỏ qua lần đã có kết quả.

  python ai/scripts/23_ck_r2_run.py ck1 --workers 2       # 9 thiết bị × 5 seed → results/raw/CK1r2
  python ai/scripts/23_ck_r2_run.py ck3 --workers 4       # {fedavg, median, trimmed} × {none, data, evade} × 5 seed
  python ai/scripts/23_ck_r2_run.py central --workers 2   # mốc tập trung (E2_shared_pdnorm) đánh giá thêm hệ V3
Sau đó: 16_ck2_mtd_emulation.py --ck1 CK1r2; 15_ck1_bench.py --ck1 CK1r2; 24_ck_r2_aggregate.py
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ai" / "src"))
RAW, TMP = ROOT / "results" / "raw", ROOT / ".tmp"
AGGS, ATTACKS = ("fedavg", "median", "trimmed"), ("none", "data", "evade")


def target(kind: str, key: str, seed: int) -> Path:
    if kind == "ck1":
        return RAW / "CK1r2" / key / f"seed={seed}" / "metrics.json"
    return RAW / "CK3r2" / (key if kind == "ck3" else "central_none") / f"seed={seed}.json"


def one(kind: str, key: str, seed: int) -> str:
    import warnings

    warnings.filterwarnings("ignore")
    from nbaiot.config import load_config

    if kind == "ck1":
        from nbaiot.ck_v2 import run_ck1_r2

        p = run_ck1_r2(load_config("CK1r2"), key, seed)
        r = p["result"]
        return (f"{key[:22]:22s} seed={seed} V1 {r['V1']['macro_f1']:.4f} | V3 {r['V1int8+NR']['macro_f1']:.4f} FPR "
                f"{r['V1int8+NR']['fpr']:.4f} | V4v2 {r['V4v2']['macro_f1']:.4f} FPR {r['V4v2']['fpr']:.4f}")
    if kind == "central":
        from nbaiot.fl import run_central

        res = run_central(load_config("E2_shared_pdnorm"), seed, nr=True)
    else:
        from nbaiot.fl_v2 import run_fl_r2

        res = run_fl_r2(load_config(), seed, *key.split("_"))
    f = target(kind, key, seed)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    m = {k: sum(v[k]["macro_f1"] for v in res["per_device"].values()) / len(res["per_device"]) for k in ("window", "window_nr")}
    return f"{key} seed={seed} macro-F1 9 client: AE {m['window']:.4f} | V3 {m['window_nr']:.4f}"


def main() -> None:
    TMP.mkdir(exist_ok=True)
    for v in ("TMP", "TEMP", "TMPDIR"):
        os.environ[v] = str(TMP)
    tempfile.tempdir = str(TMP)
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=("ck1", "ck3", "central"))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--keys", nargs="*", help="ck1: thiết bị; ck3: <gộp>_<tấn công>")
    ap.add_argument("--seeds", nargs="*", type=int)
    ap.add_argument("--one", nargs=2, metavar=("KEY", "SEED"), help="(nội bộ)")
    a = ap.parse_args()
    if a.one:
        print("RESULT " + one(a.kind, a.one[0], int(a.one[1])))
        return
    from nbaiot import cache_v2
    from nbaiot.config import load_config

    cfg = load_config()
    for d in cfg["devices"]:
        cache_v2.build(cfg, d)
    keys = a.keys or {"ck1": cfg["devices"], "ck3": [f"{g}_{k}" for k in ATTACKS for g in AGGS], "central": ["central"]}[a.kind]
    tasks = [(k, s) for s in a.seeds or cfg["seeds"] for k in keys if not target(a.kind, k, s).exists()]
    print(f"{len(tasks)} lần chạy {a.kind}", flush=True)

    def launch(k: str, s: int) -> str:
        t0 = time.time()
        p = subprocess.run([sys.executable, __file__, a.kind, "--one", k, str(s)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=os.environ.copy())
        ok = [x for x in p.stdout.splitlines() if x.startswith("RESULT")]
        return (ok[0][7:] if ok else f"LỖI {k} seed={s}: {p.stderr[-1500:]}") + f" ({time.time() - t0:.0f}s)"

    with ThreadPoolExecutor(a.workers) as pool:
        for i, f in enumerate(as_completed([pool.submit(launch, *t) for t in tasks]), 1):
            print(f"[{i}/{len(tasks)}] {f.result()}", flush=True)


if __name__ == "__main__":
    main()
