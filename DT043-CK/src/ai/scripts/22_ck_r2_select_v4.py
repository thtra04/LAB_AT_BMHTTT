"""Vòng 2 – chọn thiết kế V4 v2 CHỈ bằng dữ liệu benign DStrn/DSopt (không đọc benign test, không đọc file tấn công).

Mỗi phương án: huấn luyện trên DStrn, đặt tr*/ws* trên nửa đầu DSopt, rồi đo
  FPR  trên nửa sau DSopt;
  P1   'flood giả mạo nguồn' = các gói đầu tiên của IP nguồn mới có sẵn trong benign;
  P2   thiết bị phát nhanh gấp 3 (trọng số luồng MI_dir/H × 3);
  P3   'quét' = trọng số nguồn × 5 + thống kê luồng của các đích MỚI có sẵn trong benign.
Đạt một phép thử khi > 50% gói vượt ngưỡng (đủ cho majority vote).
Quy tắc chọn: nhiều lượt đạt nhất (tối đa 27) trong các phương án có FPR trung bình ≤ 0.005.

  python ai/scripts/22_ck_r2_select_v4.py            # seed 999 (ngoài 5 seed chính thức), ~1 phút
Đầu ra: results/tables/ckr2_v4_selection.csv (+ _by_device.csv)
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ai" / "src"))
from nbaiot import cache_v2  # noqa: E402
from nbaiot.ck_v2 import KitNETTail, TailTable  # noqa: E402
from nbaiot.config import load_config  # noqa: E402
from nbaiot.data import COLUMNS  # noqa: E402
from nbaiot.kitnet import feature_groups, hidden_size  # noqa: E402
from nbaiot.novelty import fresh_flags, fresh_threshold_scaled  # noqa: E402
from nbaiot.npnet import DenseAE, fit_early_stopping  # noqa: E402
from nbaiot.threshold import find_ws, threshold, window_votes  # noqa: E402

SEED, T = 999, {"lr": 1e-3, "batch_size": 256, "max_epochs": 40, "patience": 4}


def device_rows(d: str) -> list[dict]:
    dd = cache_v2.load(load_config("CK1r2"), d, test=False)
    tr, op, sc = dd.train, dd.opt, dd.scaler
    half, rng, groups = len(op) // 2, np.random.default_rng(SEED), feature_groups(dd.train, 10)
    kn = KitNETTail(groups)
    kn.fit(tr, op, T, rng)
    # AE trên đặc trưng đã mã hóa độ hiếm có dấu (họ phương án "enc")
    enc = lambda x: kn.feat(x) * np.where(x < kn.feat.lo[0], -1, 1).astype(np.float32)  # noqa: E731
    ke = KitNETTail(groups)
    ke.fit(enc(tr), enc(op), T, rng)
    # tầng ra của V4 vòng 1: log-RMSE chuẩn hóa → AE nhỏ
    lr = np.log(kn.rmse(tr) + 1e-6)
    mu, sd, g = lr.mean(0), np.where(lr.std(0) < 1e-8, 1, lr.std(0)), len(groups)
    zz = lambda x: ((np.log(kn.rmse(x) + 1e-6) - mu) / sd).astype(np.float32)  # noqa: E731
    out = DenseAE([g, hidden_size(g), g], rng)
    fit_early_stopping(out, zz(tr), zz(op), T, rng)

    def cand(x: np.ndarray) -> dict:
        b = np.stack([kn.feat(x)[:, i].mean(1) for i in groups], 1)
        a, e = kn.rec(kn.rmse(x)), ke.rec(ke.rmse(enc(x)))
        return {"V4 vòng 1": out.score(zz(x)), "độ hiếm, max": b.max(1), "AE, max": a.max(1),
                "AE + độ hiếm, mean": (a + b).mean(1), "AE + độ hiếm, max": (a + b).max(1),
                "AE mã hóa + độ hiếm, mean": (e + b).mean(1), "AE mã hóa + độ hiếm, max": (e + b).max(1),
                "cả ba, mean": (a + e + b).mean(1), "cả ba, max": (a + e + b).max(1)}

    col = np.array(COLUMNS)
    src = np.array([c.startswith(("MI_dir", "H_")) for c in col])
    w = src & np.array([c.endswith("weight") for c in col])
    raw = lambda z: z.astype(np.float64) * sc.std_ + sc.mean_  # noqa: E731
    base, allb = raw(op[np.random.default_rng(1).choice(len(op), 3000)]), np.vstack([tr, op])
    j = COLUMNS.index("HH_L0.01_weight")
    new = allb[allb[:, j] < (1.5 - sc.mean_[j]) / sc.std_[j]]
    p2, p3 = base.copy(), base.copy()
    p2[:, w] *= 3
    p3[:, w] *= 5
    p3[:, ~src] = raw(new[np.random.default_rng(2).choice(len(new), 3000)])[:, ~src]
    probes = {"P1": cand(allb[fresh_flags(allb, fresh_threshold_scaled(sc))]), "P2": cand(sc.transform(p2)), "P3": cand(sc.transform(p3))}
    rows = []
    for name, s in cand(op).items():
        thr = threshold(s[:half])
        ws, _ = find_ws(s[:half] > thr)
        rows.append({"device": d, "candidate": name, "ws": ws, "fpr": float(window_votes(s[half:] > thr, ws).mean()),
                     **{p: float((v[name] > thr).mean()) for p, v in probes.items()}})
    return rows


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    devs = load_config()["devices"]
    with ProcessPoolExecutor(4) as ex:
        df = pd.DataFrame([r for rows in ex.map(device_rows, sorted(devs, key=lambda d: -("Philips" in d or "838" in d))) for r in rows])
    df.to_csv(ROOT / "results" / "tables" / "ckr2_v4_selection_by_device.csv", index=False)
    s = df.groupby("candidate", sort=False).agg(**{f"{p}_dat": (p, lambda x: int((x > 0.5).sum())) for p in ("P1", "P2", "P3")},
                                                fpr_mean=("fpr", "mean"), fpr_max=("fpr", "max"), ws=("ws", "median"))
    s.insert(3, "tong_27", s.P1_dat + s.P2_dat + s.P3_dat)
    ok = s[s.fpr_mean <= 0.005]
    s["chon"] = s.index == ok.tong_27.idxmax()
    s.to_csv(ROOT / "results" / "tables" / "ckr2_v4_selection.csv")
    print(s.round(4).to_string())


if __name__ == "__main__":
    main()
