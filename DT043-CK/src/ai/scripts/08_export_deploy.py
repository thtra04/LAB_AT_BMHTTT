"""AI → BE: xuất gói triển khai cho từng thiết bị (model TFLite + scaler + ngưỡng đã hiệu chỉnh [+ NR]).

Mặc định (cuối kỳ): V3 = V1 full-int8 + bộ đếm độ mới nguồn (NR), từ lần chạy CK1 seed 42.
Vòng 2 (NR đa số k = n/2):  python ai/scripts/08_export_deploy.py --exp CK1r2
Bản giữa kỳ (chỉ AE):  python ai/scripts/08_export_deploy.py --exp E4_light
Chạy:  python ai/scripts/08_export_deploy.py
Đầu ra: artifacts/deploy/<device>/{model.tflite, scaler.json, meta.json}
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ai" / "src"))

from nbaiot.config import load_config  # noqa: E402
from nbaiot.data import window_columns  # noqa: E402

VARIANT = {"E1_baseline": "B0", "E4_light": "V1", "E4_tiny_L01": "V2", "CK1": "V3"}


def export_ck1(dev: str, seed: int, out: Path, exp: str = "CK1") -> str:
    src = ROOT / "artifacts" / "models" / exp / dev
    m = json.loads((ROOT / "results" / "raw" / exp / dev / f"seed={seed}" / "metrics.json").read_text(encoding="utf-8"))
    meta3 = json.loads((src / "v3_meta.json").read_text(encoding="utf-8"))
    r = m["result"]["V1int8+NR"]
    blob = (src / "v1_int8.tflite").read_bytes()
    (out / "model.tflite").write_bytes(blob)
    shutil.copy(src / "scaler.json", out / "scaler.json")
    meta = {"device": dev, "variant": "V3 (V1 int8 + NR)", "exp": exp, "seed": seed, "quant_mode": "int8",
            "input_dim": 115, "params": m["models"]["V1"]["params"], "feature_columns": window_columns("all"),
            "threshold": meta3["thr"], "window_size": meta3["ws"], "size_bytes": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest(), "nr": meta3["nr"],
            "test_metrics": {k: r[k] for k in ("tpr", "fpr", "macro_f1", "f1_balanced")}}
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    return f"thr={meta3['thr']:.4g} ws={meta3['ws']} NR n={meta3['nr']['n']} k={meta3['nr']['k']} size={len(blob)} B"


def export_midterm(dev: str, exp: str, mode: str, seed: int, out: Path, cfg: dict) -> str:
    src = ROOT / "artifacts" / "models" / exp / dev
    m = json.loads((ROOT / "results" / "raw" / exp / dev / f"seed={seed}" / "metrics.json").read_text(encoding="utf-8"))
    q = m["result"]["quantized"][mode]["recal"]
    blob = (src / f"{mode}.tflite").read_bytes()
    (out / "model.tflite").write_bytes(blob)
    shutil.copy(src / "scaler.json", out / "scaler.json")
    meta = {"device": dev, "variant": VARIANT.get(exp, exp), "exp": exp, "seed": seed, "quant_mode": mode,
            "input_dim": m["model"]["dims"][0], "params": m["model"]["params"],
            "feature_columns": window_columns(cfg["features"]["window"]),
            "threshold": q["thr"], "window_size": q["ws"], "size_bytes": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest(),
            "test_metrics": {k: q[k] for k in ("tpr", "fpr", "macro_f1", "f1_balanced")}}
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    return f"thr={q['thr']:.4g} ws={q['ws']} size={len(blob)} B"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", default="CK1")
    ap.add_argument("--mode", default="int8")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    cfg = load_config(None if args.exp in ("CK1", "CK1r2") else args.exp)
    for dev in cfg["devices"]:
        out = ROOT / "artifacts" / "deploy" / dev
        out.mkdir(parents=True, exist_ok=True)
        msg = export_ck1(dev, args.seed, out, args.exp) if args.exp in ("CK1", "CK1r2") else \
            export_midterm(dev, args.exp, args.mode, args.seed, out, cfg)
        print(f"{dev:45s} {msg}")


if __name__ == "__main__":
    main()
