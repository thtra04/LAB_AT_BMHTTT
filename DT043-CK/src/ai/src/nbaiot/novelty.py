"""CK1 – Bộ đếm độ mới nguồn (NR, novelty rate) cho flood giả mạo IP nguồn.

Ý tưởng: trong N-BaIoT, đặc trưng `H_L0.01_weight` là trọng số (đã suy giảm, nửa chu kỳ ~100 s) của luồng gói
mang cùng IP nguồn. Gói đầu tiên của một IP nguồn chưa từng thấy có trọng số đúng bằng 1. Một gói "nguồn mới"
đơn lẻ là bình thường (thiết bị gặp máy mới), nhưng flood giả mạo nguồn làm gần như MỌI gói đều là nguồn mới.
NR đếm số gói nguồn mới trong n gói gần nhất và cảnh báo khi số đếm ≥ k*, với k* chọn chỉ trên benign DSopt
(FPR = 0 trên DSopt, cùng nguyên tắc với ws* của Meidan). Trạng thái cần giữ ở edge: một bộ đệm vòng n bit
và một bộ đếm.
"""
from __future__ import annotations

import numpy as np

from .data import COLUMNS
from .threshold import window_votes

FRESH_COL = "H_L0.01_weight"
FRESH_THR = 1.5
FRESH_IDX = COLUMNS.index(FRESH_COL)
DEFAULT_N = 100


def fresh_threshold_scaled(scaler, col: int = FRESH_IDX, thr: float = FRESH_THR) -> float:
    """Ngưỡng 'nguồn mới' quy đổi sang không gian đã z-score của scaler (để dùng trên dữ liệu đã chuẩn hóa)."""
    return float((thr - scaler.mean_[col]) / scaler.std_[col])


def fresh_flags(x: np.ndarray, thr_scaled: float, col: int = FRESH_IDX) -> np.ndarray:
    """Cờ nguồn mới cho từng gói (x đã chuẩn hóa bằng cùng scaler dùng để tính thr_scaled)."""
    x = np.asarray(x)
    if x.ndim != 2:
        raise ValueError("x phải là ma trận 2 chiều")
    return x[:, col] < thr_scaled


def window_counts(flags: np.ndarray, n: int) -> np.ndarray:
    """Số cờ trong mỗi cửa sổ trượt n gói (bước 1) TRONG một segment.

    Segment ngắn hơn n → một giá trị duy nhất = tổng cờ của cả segment (giống quy ước của window_votes).
    """
    if n < 1:
        raise ValueError("n phải ≥ 1")
    f = np.asarray(flags, dtype=np.int64)
    if f.size == 0:
        return np.zeros(0, dtype=np.int64)
    if f.size < n:
        return np.array([f.sum()])
    c = np.concatenate([[0], np.cumsum(f)])
    return c[n:] - c[:-n]


def calibrate_k(opt_flags, n: int = DEFAULT_N) -> tuple[int, float]:
    """k* = (số cờ lớn nhất trong một cửa sổ trên DSopt) + 1, giới hạn k* ≤ n/2. Trả về (k*, FPR trên DSopt)."""
    segs = opt_flags if isinstance(opt_flags, (list, tuple)) else [opt_flags]
    counts = [window_counts(f, n) for f in segs]
    cmax = max((int(c.max()) for c in counts if c.size), default=0)
    k = max(1, min(cmax + 1, n // 2))
    allc = np.concatenate([c for c in counts if c.size]) if any(c.size for c in counts) else np.zeros(0)
    fpr = float((allc >= k).mean()) if allc.size else 0.0
    return k, fpr


def nr_decisions(flags: np.ndarray, n: int, k: int) -> np.ndarray:
    """Quyết định NR tại từng vị trí cuối cửa sổ (độ dài N-n+1, hoặc 1 nếu N < n)."""
    return window_counts(flags, n) >= k


# ----------------------------------------------------------------------------- ghép AE + NR
def aligned_decisions(ae_flags: np.ndarray | None, ws: int, nr_flags: np.ndarray | None, n: int, k: int,
                      mode: str = "or", grid: int | None = None) -> np.ndarray:
    """Quyết định mức cửa sổ trên lưới vị trí chung t ∈ [L-1, N-1], L = max(ws, n) (hoặc `grid` nếu cho trước).

    mode: 'ae' (chỉ AE vote ws), 'nr' (chỉ NR), 'or' (AE hoặc NR). Dùng cùng L cho mọi mode để so sánh công bằng.
    """
    if mode not in ("ae", "nr", "or"):
        raise ValueError(f"mode không hợp lệ: {mode}")
    N = len(ae_flags) if ae_flags is not None else len(nr_flags)
    if ae_flags is not None and nr_flags is not None and len(ae_flags) != len(nr_flags):
        raise ValueError("ae_flags và nr_flags phải cùng độ dài")
    L = grid if grid is not None else max(ws, n)
    if N == 0:
        return np.zeros(0, dtype=bool)
    if N < L:  # segment quá ngắn: một quyết định trên toàn segment
        ae = bool(window_votes(ae_flags, min(ws, N))[-1]) if mode != "nr" else False
        nr = bool(np.asarray(nr_flags, dtype=np.int64)[-n:].sum() >= k) if mode != "ae" else False
        return np.array([ae or nr])
    out = np.zeros(N - L + 1, dtype=bool)
    if mode in ("ae", "or"):
        out |= window_votes(ae_flags, ws)[L - ws:]
    if mode in ("nr", "or"):
        out |= nr_decisions(nr_flags, n, k)[L - n:]
    return out


def evaluate_decisions(seg_dec: dict[str, np.ndarray], offset: int = 0) -> dict:
    """Metric mức cửa sổ từ quyết định đã tính sẵn cho từng segment ('benign' = âm, còn lại = dương).

    offset: số mẫu phải quan sát trước vị trí quyết định đầu tiên (L-1), dùng để quy đổi độ trễ phát hiện.
    """
    from .metrics import confusion_metrics

    tp = fp = tn = fn = 0
    per_seg, delays = {}, []
    for seg, d in seg_dec.items():
        d = np.asarray(d, dtype=bool)
        pos = int(d.sum())
        if seg == "benign":
            fp += pos
            tn += d.size - pos
        else:
            tp += pos
            fn += d.size - pos
            per_seg[seg] = float(pos / d.size) if d.size else 0.0
            idx = np.flatnonzero(d)
            delays.append(float(idx[0] + offset + 1) if idx.size else np.nan)
    out = confusion_metrics(tp, fp, tn, fn)
    out["recall_per_attack"] = per_seg
    out["detect_delay_samples_mean"] = float(np.nanmean(delays)) if delays and not np.isnan(delays).all() else float("nan")
    out["undetected_attacks"] = int(np.isnan(delays).sum()) if delays else 0
    return out
