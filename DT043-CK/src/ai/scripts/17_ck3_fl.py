"""CK3 – Học liên kết: 3 cách gộp (FedAvg, median, trimmed-mean) × 3 kịch bản (không tấn công, đầu độc dữ liệu,
khuếch đại cập nhật) × 5 seed. Mỗi lần chạy một subprocess; bỏ qua lần đã có kết quả.

Ví dụ:
  python ai/scripts/17_ck3_fl.py --workers 3
  python ai/scripts/17_ck3_fl.py --aggs fedavg --attacks none --seeds 42 --workers 1   # thử nhanh
Đầu ra: results/raw/CK3/<gộp>_<tấn công>/seed=<s>.json
Hậu kiểm (post-hoc, không ghi đè kết quả chính):
  python ai/scripts/17_ck3_fl.py --aggs fedavg --attacks none --seeds 42 1337 --rounds 120 --out CK3_posthoc
Vòng 2 trong báo cáo chạy bằng 23_ck_r2_run.py (fl_v2.py). Hai lệnh dưới là kịch bản thử thêm, không dùng trong báo cáo
(đánh giá thêm hệ V3 tại client; "central" = mốc tập trung):
  python ai/scripts/17_ck3_fl.py --nr --out CK3v2 --attacks none volume replace --workers 3
  python ai/scripts/17_ck3_fl.py --nr --out CK3v2 --aggs central --attacks none --workers 2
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


def one(agg: str, attack: str, seed: int, rounds: int, out: str = "CK3", nr: bool = False, local_epochs: int = 1) -> None:
    _env()
    import warnings

    warnings.filterwarnings("ignore")
    from nbaiot.config import load_config
    from nbaiot.fl import run_central, run_fl

    if agg == "central":
        res = run_central(load_config("E2_shared_pdnorm"), seed, nr)
    else:
        res = run_fl(load_config(), seed, agg, attack, None if attack == "none" else MALICIOUS, rounds=rounds, local_epochs=local_epochs, nr=nr)
    res["malicious_designated"] = MALICIOUS
    f = OUT.parent / out / f"{agg}_{attack}" / f"seed={seed}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    msg = f"RESULT {agg} {attack} seed={seed} rounds={res.get('rounds_run', res.get('epochs_run'))}"
    for key, label in (("window", "honest_macroF1"), ("window_nr", "honest_macroF1_NR")):
        v = [r[key]["macro_f1"] for d, r in res["per_device"].items() if d != MALICIOUS and key in r]
        if v:
            msg += f" {label}={sum(v) / len(v):.4f}"
    print(msg)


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
    ap.add_argument("--nr", action="store_true", help="đánh giá thêm AE + NR cục bộ (hệ V3) tại client")
    ap.add_argument("--local-epochs", type=int, default=1)
    ap.add_argument("--one", nargs=3, metavar=("AGG", "ATTACK", "SEED"))
    a = ap.parse_args()
    if a.one:
        one(a.one[0], a.one[1], int(a.one[2]), a.rounds, a.out, a.nr, a.local_epochs)
        return
    tasks = [(g, k, s) for s in a.seeds for k in a.attacks for g in a.aggs
             if a.force or not (OUT.parent / a.out / f"{g}_{k}" / f"seed={s}.json").exists()]
    print(f"{len(tasks)} lần chạy FL cần thực hiện", flush=True)

    def launch(g, k, s):
        t0 = time.time()
        p = subprocess.run([sys.executable, __file__, "--one", g, k, str(s), "--rounds", str(a.rounds), "--out", a.out]
                           + (["--nr"] if a.nr else []) + ["--local-epochs", str(a.local_epochs)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=os.environ.copy())
        line = [x for x in p.stdout.splitlines() if x.startswith("RESULT")]
        return (line[0] if line else f"LỖI {g} {k} seed={s}: {p.stderr[-1500:]}") + f" ({time.time() - t0:.0f}s)"

    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        futs = [pool.submit(launch, *t) for t in tasks]
        for i, f in enumerate(as_completed(futs), 1):
            print(f"[{i}/{len(tasks)}] {f.result()}", flush=True)


if __name__ == "__main__":
    main()
