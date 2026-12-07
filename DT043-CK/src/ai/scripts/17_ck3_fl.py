"""CK3 – Học liên kết: 3 cách gộp (FedAvg, median, trimmed-mean) × 3 kịch bản (không tấn công, đầu độc dữ liệu,
khuếch đại cập nhật) × 5 seed. Mỗi lần chạy một subprocess; bỏ qua lần đã có kết quả.

Ví dụ:
  python ai/scripts/17_ck3_fl.py --workers 3
  python ai/scripts/17_ck3_fl.py --aggs fedavg --attacks none --seeds 42 --workers 1   # thử nhanh
Đầu ra: results/raw/CK3/<gộp>_<tấn công>/seed=<s>.json
Hậu kiểm (post-hoc, không ghi đè kết quả chính):
  python ai/scripts/17_ck3_fl.py --aggs fedavg --attacks none --seeds 42 1337 --rounds 120 --out CK3_posthoc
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
TMP = ROOT / ".tmp"
MALICIOUS = "Provision_PT_737E_Security_Camera"
OUT = ROOT / "results" / "raw" / "CK3"


def _env() -> None:
    TMP.mkdir(exist_ok=True)
    for k in ("TMP", "TEMP", "TMPDIR"):
        os.environ[k] = str(TMP)
    tempfile.tempdir = str(TMP)
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")


def one(agg: str, attack: str, seed: int, rounds: int, out: str = "CK3") -> None:
    _env()
    import warnings

    warnings.filterwarnings("ignore")
    from nbaiot.config import load_config
    from nbaiot.fl import run_fl

    cfg = load_config()
    res = run_fl(cfg, seed, agg, attack, None if attack == "none" else MALICIOUS, rounds=rounds)
    res["malicious_designated"] = MALICIOUS
    f = OUT.parent / out / f"{agg}_{attack}" / f"seed={seed}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    honest = [v["window"]["macro_f1"] for d, v in res["per_device"].items() if d != MALICIOUS]
    print(f"RESULT {agg} {attack} seed={seed} rounds={res['rounds_run']} honest_macroF1={sum(honest)/len(honest):.4f}")


def main() -> None:
    _env()
    ap = argparse.ArgumentParser()
    ap.add_argument("--aggs", nargs="*", default=["fedavg", "median", "trimmed"])
    ap.add_argument("--attacks", nargs="*", default=["none", "data", "boost"])
    ap.add_argument("--seeds", nargs="*", type=int, default=[42, 1337, 2024, 7, 123])
    ap.add_argument("--rounds", type=int, default=40)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--out", default="CK3", help="thư mục con của results/raw (vd CK3_posthoc cho chạy hậu kiểm)")
    ap.add_argument("--one", nargs=3, metavar=("AGG", "ATTACK", "SEED"))
    a = ap.parse_args()
    if a.one:
        one(a.one[0], a.one[1], int(a.one[2]), a.rounds, a.out)
        return
    tasks = [(g, k, s) for s in a.seeds for k in a.attacks for g in a.aggs
             if a.force or not (OUT.parent / a.out / f"{g}_{k}" / f"seed={s}.json").exists()]
    print(f"{len(tasks)} lần chạy FL cần thực hiện", flush=True)

    def launch(g, k, s):
        t0 = time.time()
        p = subprocess.run([sys.executable, __file__, "--one", g, k, str(s), "--rounds", str(a.rounds), "--out", a.out],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=os.environ.copy())
        line = [x for x in p.stdout.splitlines() if x.startswith("RESULT")]
        return (line[0] if line else f"LỖI {g} {k} seed={s}: {p.stderr[-1500:]}") + f" ({time.time() - t0:.0f}s)"

    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        futs = [pool.submit(launch, *t) for t in tasks]
        for i, f in enumerate(as_completed(futs), 1):
            print(f"[{i}/{len(tasks)}] {f.result()}", flush=True)


if __name__ == "__main__":
    main()
