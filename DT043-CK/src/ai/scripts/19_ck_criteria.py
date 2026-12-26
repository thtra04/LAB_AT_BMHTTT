"""Đối chiếu 6 tiêu chí cuối kỳ (tailieu/docs/tieu_chi_thanh_cong_CK.md, chốt 07/12/2026 trước khi chạy).

Cách đọc tiêu chí khi văn bản chưa nói rõ (chốt cùng lúc viết script, trước khi chạy CK2/CK3, chọn cách CHẶT hơn):
  * CK-RQ3: "gói model V3 int8" = tổng model.tflite + scaler.json + meta.json của gói triển khai, lấy thiết bị lớn nhất;
    chi phí p95 của NR = p95(v1+nr) − p95(v1), trung bình 2 vòng đo xen kẽ.
  * CK-RQ5: xét cả 2 loại kẻ tấn công (hỗn hợp, né tránh) × 2 chu kỳ lai (T=20, T=60, kỹ thuật S+D) = 4 cấu hình;
    đạt khi CẢ 4 cấu hình: ASR giảm ≥ 20% so với time-based nội suy cùng số move VÀ exposure < lai V1 cùng T.
  * CK-RQ6: xem 18_ck3_aggregate.py.

Chạy (sau 14, 15, 16, 18 và 08_export_deploy):  python ai/scripts/19_ck_criteria.py
Đầu ra: results/tables/ck_criteria_check.csv, results/ck_criteria.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TAB = ROOT / "results" / "tables"


def rq3(edge: str = "CK1_edge") -> dict:
    b = pd.read_csv(ROOT / "results" / "raw" / edge / "bench.csv")
    p95 = b.groupby("loop").p95_us.mean()
    add = p95["v1+nr"] - p95["v1"]
    state = int(b.nr_state_bytes.max())
    sizes = []
    for d in (ROOT / "artifacts" / "deploy").iterdir():
        if (d / "meta.json").exists():
            sizes.append(sum((d / f).stat().st_size for f in ("model.tflite", "scaler.json", "meta.json")))
    pkg = max(sizes) if sizes else float("nan")
    return {"RQ": "CK-RQ3", "criterion": "p95 tăng ≤ 1 µs/mẫu, trạng thái NR ≤ 1 KB, gói V3 ≤ 50 KB",
            "value": f"p95 v1 {p95['v1']:.2f} µs → v1+nr {p95['v1+nr']:.2f} µs (+{add:.2f} µs); trạng thái {state} B; "
                     f"gói lớn nhất {pkg / 1024:.1f} KB",
            "pass": bool(add <= 1.0 and state <= 1024 and pkg <= 50 * 1024)}


def rq5(prefix: str = "ck2_") -> dict:
    c = pd.read_csv(TAB / f"{prefix}vs_time_same_budget.csv")
    parts, ok = [], True
    for att in ("mixed", "evasive"):
        d = c[c.attacker == att].set_index("policy")
        for t in (20, 60):
            v3, v1 = d.loc[f"hybrid V3 T={t}"], d.loc[f"hybrid V1 T={t}"]
            good = v3.rel_reduction >= 0.20 and v3.exposure_per_100 < v1.exposure_per_100
            ok &= bool(good)
            parts.append(f"{att} T={t}: ASR {v3.asr:.3f} vs time {v3.asr_time_same_moves:.3f} "
                         f"(−{100 * v3.rel_reduction:.0f}%), exposure {v3.exposure_per_100:.1f} vs V1 "
                         f"{v1.exposure_per_100:.1f} {'✓' if good else '✗'}")
    return {"RQ": "CK-RQ5", "criterion": "lai V3 giảm ASR ≥ 20% so với time-based cùng số move và exposure < lai V1 "
                                         "(2 kẻ tấn công × T=20, 60)", "value": "; ".join(parts), "pass": ok}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rows = pd.read_csv(TAB / "ck1_criteria_partial.csv").to_dict("records")
    for fn in (rq3, rq5):
        try:
            rows.append(fn())
        except (FileNotFoundError, KeyError) as e:
            rows.append({"RQ": fn.__name__.upper().replace("RQ", "CK-RQ"), "criterion": "", "value": f"thiếu dữ liệu: {e}",
                         "pass": False})
    try:
        for r in pd.read_csv(TAB / "ck3_criteria.csv").to_dict("records"):
            rows.append({"RQ": r["criterion"], "criterion": r["target"], "value": r["observed"], "pass": r["pass"]})
    except FileNotFoundError as e:
        rows.append({"RQ": "CK-RQ6", "criterion": "", "value": f"thiếu dữ liệu: {e}", "pass": False})
    df = pd.DataFrame(rows)
    df["order"] = df.RQ.str.extract(r"RQ(\d)")[0].astype(int)
    df = df.sort_values(["order", "RQ"]).drop(columns="order")
    df.to_csv(TAB / "ck_criteria_check.csv", index=False)
    txt = df.to_string(index=False)
    print(txt)
    print(f"\nĐạt {int(df['pass'].sum())}/{len(df)}")
    (ROOT / "results" / "ck_criteria.log").write_text(txt + f"\n\nĐạt {int(df['pass'].sum())}/{len(df)}\n",
                                                       encoding="utf-8")


if __name__ == "__main__":
    main()
