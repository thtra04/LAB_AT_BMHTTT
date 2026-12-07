"""Báo cáo cuối kỳ – Chương 3 (CK1), Chương 4 (CK2), Chương 5 (CK3). Mọi con số đọc từ results/tables (script 14–19)."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from chapters_results import SHORT
from docx_helpers import Report



def _mag(x):
    """3,1e7 → "khoảng 31 triệu"."""
    for v, w in ((1e9, "tỉ"), (1e6, "triệu"), (1e3, "nghìn")):
        if x >= v:
            return f"khoảng {x / v:.0f} {w}"
    return f"khoảng {x:.0f}"

def f(x, d=4):
    return "–" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{d}f}"


class CK:
    """Đọc mọi bảng cuối kỳ một lần."""

    def __init__(self, root):
        T = root / "results" / "tables"
        self.root, self.T, self.F = root, T, root / "results" / "figures"
        self.c1 = pd.read_csv(T / "ck1_summary_by_config.csv").set_index("config")
        self.c1runs = pd.read_csv(T / "ck1_runs_long.csv")
        self.c1tests = pd.read_csv(T / "ck1_stat_tests.csv").set_index("test")
        self.c1abl = pd.read_csv(T / "ck1_ablation_nr_window.csv")
        self.c1delay = pd.read_csv(T / "ck1_stream_delay_median.csv").set_index("config")
        self.c1fresh = pd.read_csv(T / "ck1_fresh_rate_by_device.csv").set_index("device")
        self.c1rep = pd.read_csv(T / "ck1_reproduce_midterm_V1.csv")
        self.c1rpa = pd.read_csv(T / "ck1_recall_per_attack.csv").set_index("config")
        self.bench = pd.read_csv(root / "results" / "raw" / "CK1_edge" / "bench.csv")
        self.c2conf = pd.read_csv(T / "ck2_detector_config.csv")
        self.c2 = pd.read_csv(T / "ck2_policies.csv")
        self.c2same = pd.read_csv(T / "ck2_vs_time_same_budget.csv")
        self.trace = json.loads((root / "results" / "ck2_trace_example.json").read_text(encoding="utf-8"))
        self.c3 = pd.read_csv(T / "ck3_summary.csv")
        self.c3delta = pd.read_csv(T / "ck3_attack_delta.csv")
        self.c3cen = pd.read_csv(T / "ck3_vs_centralized.csv").iloc[0]
        self.c3dev = pd.read_csv(T / "ck3_per_device_none.csv").set_index("device")
        self.c3meta = pd.read_csv(T / "ck3_runs_meta.csv")
        ph = T / "ck3_posthoc_rounds.csv"
        self.c3ph = pd.read_csv(ph) if ph.exists() else None
        phd = T / "ck3_posthoc_per_device.csv"
        self.c3phdev = pd.read_csv(phd).set_index("device") if phd.exists() else None
        self.crit = pd.read_csv(T / "ck_criteria_check.csv")

    def dev_mean(self, config, col="macro_f1"):
        g = self.c1runs[self.c1runs.config == config]
        return g.groupby("device")[col].mean()


# ============================================================================ CK1
def ch3_ck1(R: Report, X: CK):
    c = X.c1
    R.h1("Chương 3. CK1 – Bắt flood tcp/udp giả mạo nguồn")
    R.h2("3.1 Phân tích nguyên nhân gốc")
    fr = X.c1fresh
    ben = fr["fresh:benign"] * 100
    R.para("Đặc trưng AfterImage của N-BaIoT được tính theo luồng: với mỗi gói, thống kê cập nhật dần (trọng số suy giảm "
           "theo thời gian, λ = 0,01 tương ứng cửa sổ ~100 s) theo IP nguồn (H), theo cặp MAC–IP (MI), theo kênh (HH) và "
           "theo socket (HH_jit, HpHp). Đặc trưng **H_L0.01_weight** là \"số gói\" (có suy giảm) đã thấy từ IP nguồn của "
           "gói hiện tại trong ~100 s gần nhất; giá trị ≈ 1 nghĩa là IP nguồn **chưa từng thấy**.")
    R.para(f"Flood tcp/udp của BASHLITE giả mạo IP nguồn ngẫu nhiên, nên gần như mọi gói đều đến từ một nguồn \"mới\": "
           f"tỉ lệ gói có H_L0.01_weight < 1,5 là {100 * fr['fresh:gafgyt/tcp'].mean():.2f}% (tcp) và "
           f"{100 * fr['fresh:gafgyt/udp'].mean():.2f}% (udp), trong khi benign test chỉ {ben.min():.2f}–{ben.max():.2f}% "
           f"và mọi loại tấn công khác < 0,01% (Hình {R.n_fig + 1}). Với một AE, mỗi gói như vậy trông giống gói đầu tiên "
           "của một luồng benign hợp lệ – MSE thấp – nên AE bỏ sót. Nhưng **một chuỗi dài** gói nguồn mới thì không bao "
           "giờ xuất hiện trong benign. Vì vậy cần một tín hiệu theo **tốc độ** chứ không theo từng gói.")
    R.figure(X.F / "fig_ck1_fresh_rate.png", "Tỉ lệ gói \"nguồn mới\" (H_L0.01_weight < 1,5) theo loại lưu lượng, "
                                            "trung bình 9 thiết bị", width_cm=13)
    R.h2("3.2 Bộ đếm độ mới nguồn (NR) và V3")
    R.para("Với mỗi gói t của một thiết bị, cờ nguồn mới f_t = 1[H_L0.01_weight_t < 1,5] (ngưỡng 1,5 trên giá trị gốc, "
           "đổi sang không gian z-score bằng scaler của thiết bị). NR đếm số cờ trong n gói gần nhất "
           "c_t = Σ_{i=t−n+1..t} f_i và cảnh báo khi c_t ≥ k*. Tham số:")
    R.bullets([
        "n = 100 gói (chốt trước); ablation n ∈ {20, 50, 100, 200, 500} chỉ để báo cáo độ nhạy.",
        "k* = max_t c_t trên benign DSopt + 1 (FPR = 0 trên DSopt – cùng nguyên tắc chọn ws*), giới hạn k* ≤ n/2. "
        "**Không** dùng dữ liệu tấn công để chọn bất kỳ tham số nào.",
        "**V3** = V1 int8 (ngưỡng đã hiệu chỉnh, vote ws*) **hoặc** NR. Một vị trí t chỉ được đánh giá khi đã đủ cả hai "
        "cửa sổ (lưới L = max(ws*, n)); V1, B0, IF và mọi cấu hình \"+NR\" được đánh giá lại trên **cùng lưới** để so "
        "sánh công bằng. Kiểm tra: trên lưới giữa kỳ, V1 tái tạo đúng số liệu giữa kỳ (mục 3.9).",
        "Trên edge, NR chỉ cần một bộ đệm vòng n byte (có thể nén n bit) và một bộ đếm: mỗi gói 1 phép so sánh, 1 phép "
        "cộng, 1 phép trừ.",
    ])
    R.h2("3.3 V4 – ensemble AE nhỏ theo nhóm đặc trưng (KitNET-lite)")
    p4 = X.c1runs[X.c1runs.config == "V4"].params.median()
    R.para("V4 thử câu hỏi ngược lại: thay đổi **kiến trúc** (không thêm NR) có tự sửa được lỗ hổng không. Lấy cảm hứng từ "
           "KitNET (Mirsky et al., 2018 – chính là bộ trích đặc trưng mà N-BaIoT dùng): (1) phân cụm phân cấp average "
           "linkage trên khoảng cách 1 − |tương quan| tính trên DStrn, tách đệ quy tới khi mỗi nhóm ≤ 10 đặc trưng; (2) mỗi "
           "nhóm g đặc trưng có một AE g → ⌈0,75g⌉ → g, gói chung thành một model và xuất **một** file TFLite int8; (3) tầng "
           "đầu ra là AE nhỏ trên vector log-RMSE đã chuẩn hóa của các nhóm, chạy bằng numpy. Điểm bất thường là MSE của "
           f"tầng đầu ra; ngưỡng và ws* chọn như V1. V4 có trung vị {p4:,.0f} tham số (≈ {p4 / 8059:.0%} của V1).")
    R.h2("3.4 Thiết lập")
    R.para("Ma trận CK1: 9 thiết bị × 5 seed = 45 lần chạy; mỗi lần chạy huấn luyện lại B0, V1, IF, V4 với đúng quy trình "
           "giữa kỳ (cùng chia dữ liệu, cùng seed), lượng tử hóa V1 và V4 sang int8 có hiệu chỉnh ngưỡng, rồi đánh giá 13 "
           "cấu hình trên cùng lưới vị trí. Ngoài các chỉ số mức cửa sổ, đo **độ trễ phát hiện kiểu luồng**: số gói từ đầu "
           "đoạn tấn công tới cảnh báo đầu tiên khi bộ phát hiện chạy liên tục (trung vị qua thiết bị × seed). Kiểm định "
           "Wilcoxon theo thiết bị (trung bình 5 seed) với hiệu chỉnh Holm cho nhóm so sánh CK1.")

    R.h2("3.5 Kết quả tổng quan")
    rows = []
    for k in ["B0", "V1", "V1int8", "IF", "V4", "V4int8", "NR", "B0+NR", "IF+NR", "V4int8+NR", "V1int8+NR"]:
        r = c.loc[k]
        size = "–" if not np.isfinite(r.size_bytes) else f"{r.size_bytes / 1024:.1f} KB"
        par = "–" if not np.isfinite(r.params) else f"{r.params:,.0f}"
        rows.append([r.label, par, size, f"{r.macro_f1_mean:.4f} ± {r.macro_f1_ci95:.4f}", f(r.tpr_mean), f(r.fpr_mean),
                     f(r.mcc_mean), f(r["rec:gafgyt/tcp"], 3), f(r["rec:gafgyt/udp"], 3)])
    R.table(pd.DataFrame(rows, columns=["Cấu hình", "Tham số", "Kích thước", "macro-F1 ± KTC95", "TPR", "FPR", "MCC",
                                        "rec tcp", "rec udp"]),
            "CK1 – kết quả mức cửa sổ trên cùng lưới vị trí (9 thiết bị × 5 seed)", font=8,
            col_widths_cm=[3.4, 1.4, 1.5, 2.6, 1.3, 1.3, 1.3, 1.1, 1.1])
    v1, v3, iff, v4 = c.loc["V1int8"], c.loc["V1int8+NR"], c.loc["IF"], c.loc["V4int8"]
    R.para(f"V3 nâng macro-F1 của V1 int8 từ {v1.macro_f1_mean:.3f} lên **{v3.macro_f1_mean:.3f}** và TPR từ "
           f"{v1.tpr_mean:.3f} lên **{v3.tpr_mean:.3f}**; recall gafgyt/tcp và udp từ {v1['rec:gafgyt/tcp']:.2f} / "
           f"{v1['rec:gafgyt/udp']:.2f} lên {v3['rec:gafgyt/tcp']:.3f} / {v3['rec:gafgyt/udp']:.3f}. Cái giá là FPR tăng từ "
           f"{v1.fpr_mean:.4f} lên {v3.fpr_mean:.4f} (mục 3.7). V3 vượt Isolation Forest ({iff.macro_f1_mean:.3f}) – "
           "baseline tốt nhất giữa kỳ. NR một mình gần như vô dụng với 8 loại tấn công còn lại (TPR "
           f"{c.loc['NR'].tpr_mean:.3f}): hai thành phần bổ sung cho nhau. Thêm NR vào B0 hay IF cũng cho mức cải thiện tương "
           f"tự (B0+NR {c.loc['B0+NR'].macro_f1_mean:.3f}, IF+NR {c.loc['IF+NR'].macro_f1_mean:.3f}), tức là lợi ích đến "
           f"từ tín hiệu tốc độ, không phụ thuộc model. V4 int8 đạt {v4.macro_f1_mean:.3f}: đổi kiến trúc "
           f"{'không' if v4['rec:gafgyt/tcp'] < 0.9 else ''} sửa được tcp/udp (recall {v4['rec:gafgyt/tcp']:.2f} / "
           f"{v4['rec:gafgyt/udp']:.2f}).")
    R.figure(X.F / "fig_ck1_recall_per_attack.png", "CK1 – recall theo loại tấn công (TB 9 thiết bị × 5 seed)", width_cm=16)

    R.h2("3.6 Kết quả theo thiết bị")
    rec = X.c1runs[X.c1runs.config.isin(["V1int8", "V1int8+NR"])].groupby(["device", "config"])[
        ["rec:gafgyt/tcp", "rec:gafgyt/udp", "fpr", "macro_f1"]].mean().unstack()
    nr_fpr = X.dev_mean("NR", "fpr")
    k = X.c1runs[X.c1runs.config == "V1int8+NR"]
    rows = []
    for d in rec.index:
        rows.append([SHORT.get(d, d), f"{rec.loc[d, ('rec:gafgyt/tcp', 'V1int8')]:.3f}",
                     f"{rec.loc[d, ('rec:gafgyt/tcp', 'V1int8+NR')]:.3f}",
                     f"{rec.loc[d, ('rec:gafgyt/udp', 'V1int8')]:.3f}", f"{rec.loc[d, ('rec:gafgyt/udp', 'V1int8+NR')]:.3f}",
                     f"{rec.loc[d, ('fpr', 'V1int8')]:.4f}", f"{nr_fpr[d]:.4f}", f"{rec.loc[d, ('fpr', 'V1int8+NR')]:.4f}",
                     f"{rec.loc[d, ('macro_f1', 'V1int8+NR')]:.4f}"])
    R.table(pd.DataFrame(rows, columns=["Thiết bị", "tcp V1", "tcp V3", "udp V1", "udp V3", "FPR V1", "FPR NR",
                                        "FPR V3", "macro-F1 V3"]),
            "Recall tcp/udp, FPR theo thiết bị (TB 5 seed; V1 = V1 int8)", font=8,
            col_widths_cm=[2.0, 1.5, 1.5, 1.5, 1.5, 1.7, 1.7, 1.7, 2.0])
    R.figure(X.F / "fig_ck1_macro_f1_by_device.png", "CK1 – macro-F1 theo thiết bị (TB 5 seed)", width_cm=16)

    R.h2("3.7 Báo động giả của NR")
    fk = X.c1fresh[["k", "fresh:opt", "fresh:benign"]].copy()
    fk["nr_fpr"] = nr_fpr
    rows = [[SHORT.get(d, d), int(r.k), f"{100 * r['fresh:opt']:.2f}%", f"{100 * r['fresh:benign']:.2f}%", f"{r.nr_fpr:.4f}"]
            for d, r in fk.iterrows()]
    R.table(pd.DataFrame(rows, columns=["Thiết bị", "k* (seed 42)", "% nguồn mới DSopt", "% nguồn mới test",
                                        "FPR của NR (TB 5 seed)"]), "k* và báo động giả của NR theo thiết bị",
            font=9, col_widths_cm=[2.6, 2.2, 3.4, 3.4, 4.0])
    worst = fk.nr_fpr.idxmax()
    R.para(f"Báo động giả của V3 chủ yếu đến từ NR ở vài thiết bị (lớn nhất {SHORT.get(worst, worst)}, FPR của NR "
           f"{fk.nr_fpr.max():.4f}). Nguyên nhân: k* được chọn sao cho FPR = 0 trên DSopt, nhưng benign test (đoạn cuối "
           "theo thời gian) có những đợt nhiều nguồn mới dày hơn DSopt – ví dụ khi thiết bị khởi động lại kết nối tới "
           "nhiều máy chủ đám mây – nên vượt k*. Ở các thiết bị có tỉ lệ nguồn mới trong benign rất thấp, k* nhỏ (2–4) "
           "khiến NR nhạy với các đợt như vậy. Đây là **cùng hiện tượng trôi phân phối** đã làm ws* của giữa kỳ dài hơn "
           "paper: chọn ngưỡng \"FPR = 0 trên một đoạn benign ngắn\" không bảo đảm FPR = 0 trên đoạn sau.")

    R.h2("3.8 Kiểm định thống kê")
    show = ["CK-RQ2: V3 > V1 int8", "CK-RQ2: V3 > V1 fp32", "V3 vs IF", "B0+NR > B0", "IF+NR > IF", "CK-RQ4: V4 > V1",
            "V4 int8 > V1 int8", "FPR: V3 vs V1 int8"]
    t = X.c1tests.loc[[s for s in show if s in X.c1tests.index]].reset_index()
    t = t[["test", "alternative", "n", "mean_diff", "wins", "ties", "p", "p_holm"]]
    t.columns = ["So sánh", "Giả thuyết", "n", "Δ trung bình", "Thắng", "Hòa", "p", "p (Holm)"]
    R.table(t, "Wilcoxon theo thiết bị (trung bình 5 seed); Δ = A − B", font=8, decimals=4,
            col_widths_cm=[4.2, 2.0, 0.8, 2.0, 1.2, 1.0, 1.8, 1.8])
    R.para("Với n = 9 thiết bị, p nhỏ nhất có thể của Wilcoxon một phía là 1/512 ≈ 0,002; khi V3 thắng V1 ở cả 9 thiết bị "
           "thì p đạt mức này. Kiểm định FPR hai phía cho thấy mức tăng báo động giả có ý nghĩa hay không – đây là chi phí "
           "của NR cần báo cáo cùng với lợi ích.")

    R.h2("3.9 Ablation cửa sổ n, độ trễ phát hiện và kiểm tra tái lập")
    ab = X.c1abl[X.c1abl["mode"] == "or"][["n", "k", "tpr", "fpr", "macro_f1", "recall_tcp", "recall_udp",
                                            "detect_delay_samples_mean"]]
    ab.columns = ["n", "k* TB", "TPR", "FPR", "macro-F1", "rec tcp", "rec udp", "trễ (gói)"]
    R.table(ab, "Ablation cửa sổ NR cho V3 (TB thiết bị × seed; n = 100 là giá trị chốt trước)", font=9, decimals=4)
    R.figure(X.F / "fig_ck1_ablation_n.png", "Ablation cửa sổ NR: FPR và recall tcp/udp theo n", width_cm=13)
    dl = X.c1delay
    R.para(f"Độ trễ phát hiện kiểu luồng (trung vị, gói): với gafgyt/tcp, V1 int8 cần {f(dl.loc['V1int8', 'gafgyt/tcp'], 0)} "
           f"gói (khi bắt được) còn V3 chỉ {f(dl.loc['V1int8+NR', 'gafgyt/tcp'], 1)} gói; gafgyt/udp "
           f"{f(dl.loc['V1int8', 'gafgyt/udp'], 0)} → {f(dl.loc['V1int8+NR', 'gafgyt/udp'], 1)} gói. Với các loại khác, độ "
           "trễ không đổi vì AE đã bắt trước NR. NR phản ứng sau k* gói nguồn mới, ngắn hơn nhiều so với cửa sổ biểu "
           "quyết ws* của AE.")
    rep = X.c1rep
    if len(rep):
        R.para(f"**Kiểm tra tái lập:** đánh giá V1 trên lưới giữa kỳ cho đúng macro-F1 giữa kỳ ở {len(rep)} lần chạy "
               f"(|Δ| lớn nhất {rep.abs_diff.max():.1e}); như vậy khác biệt giữa các cấu hình CK1 chỉ đến từ phương pháp "
               "mới và lưới đánh giá chung, không đến từ việc huấn luyện lại.")

    R.h2("3.10 Chi phí ở edge")
    b = X.bench.groupby("loop")[["p50_us", "p95_us", "p99_us", "throughput_samples_s", "energy_proxy_uJ",
                                  "rss_delta_mb", "size_bytes", "nr_state_bytes"]].mean()
    order = [x for x in ["v1", "v1+nr", "v1_full", "v4"] if x in b.index]
    names = {"v1": "V1 int8: invoke (như giữa kỳ)", "v1+nr": "V1 int8 + cập nhật NR",
             "v1_full": "V3 đầy đủ (lượng tử, MSE, so ngưỡng, NR)", "v4": "V4 int8 (tổ hợp + tầng đầu ra)"}
    rows = [[names[k], f"{b.loc[k, 'p50_us']:.2f}", f"{b.loc[k, 'p95_us']:.2f}", f"{b.loc[k, 'p99_us']:.2f}",
             f"{b.loc[k, 'throughput_samples_s']:,.0f}", f"{b.loc[k, 'energy_proxy_uJ']:.1f}",
             f"{b.loc[k, 'size_bytes'] / 1024:.1f}"] for k in order]
    R.table(pd.DataFrame(rows, columns=["Vòng đo mỗi gói", "p50 µs", "p95 µs", "p99 µs", "mẫu/s", "E proxy µJ",
                                        "Model KB"]),
            "Edge benchmark CK1 (1 luồng, ghim 1 E-core, batch 1, TB 2 vòng đo xen kẽ)", font=8,
            col_widths_cm=[5.6, 1.5, 1.5, 1.5, 2.0, 1.8, 1.6])
    add = b.loc["v1+nr", "p95_us"] - b.loc["v1", "p95_us"]
    R.para(f"NR thêm {add:.2f} µs vào p95 mỗi gói (Python thuần; trong C chỉ vài nano-giây) và "
           f"{int(b.nr_state_bytes.max())} byte trạng thái. Đường đi đầy đủ của V3 (lượng tử hóa đầu vào, giải lượng tử, "
           f"MSE, so ngưỡng, NR) tốn {b.loc['v1_full', 'p95_us']:.1f} µs p95, chủ yếu do chi phí gọi numpy cho mảng nhỏ, "
           f"vẫn > {1e6 / b.loc['v1_full', 'p95_us']:,.0f} mẫu/s. V4 chậm hơn nhiều "
           f"({b.loc['v4', 'p95_us']:.0f} µs) vì nhiều lớp nhỏ và tầng đầu ra chạy ngoài TFLite.")


# ============================================================================ CK2
def trace_figure(X: CK, out):
    """Vẽ vết thời gian của 2 lần chạy minh họa (kẻ tấn công né tránh, lai V1 vs lai V3, cùng seed)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    vms = ["V1", "V2", "V3", "V4", "V5", "V6", "V7"]
    fig, axes = plt.subplots(2, 1, figsize=(10, 4.4), sharex=True)
    for ax, det in zip(axes, ("V1", "V3")):
        tr = X.trace[det]
        tl = [e for e in tr["timeline"] if e["t"] >= 0]
        for e in tl:
            for v in e.get("fh", []):
                if v in vms:
                    ax.barh(vms.index(v), 1, left=e["t"], color="#d62728", alpha=0.55, height=0.7, lw=0)
            for v in e.get("alarm", []):
                ax.plot(e["t"] + 0.5, vms.index(v) + 0.38, "|", color="#ff7f0e", ms=4)
            for v, kind in e.get("mtd", []):
                ax.plot(e["t"] + 0.5, vms.index(v), "v" if kind == "event" else "o",
                        color="#1f77b4" if kind == "event" else "0.4", ms=5 if kind == "event" else 3.5)
            if e.get("win"):
                ax.axvline(e["t"], color="k", lw=1.2)
                ax.text(e["t"] + 2, 6.4, "chiếm V8", fontsize=8)
        ax.set_yticks(range(len(vms)), vms, fontsize=8)
        ax.set_ylim(-0.6, 7.0)
        ax.set_title(f"MTD lai kích hoạt bởi {det} (T = 60) – " + ("thành công" if tr["success"] else "phòng thủ được")
                     + f", {tr['moves']} lần MTD", fontsize=9)
        ax.grid(axis="x", alpha=0.3)
    axes[-1].set_xlabel("bước thời gian (đỏ: VM bị chiếm; | cam: cảnh báo; ▼ xanh: MTD sự kiện; ● xám: MTD định kỳ)",
                        fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def ch4_ck2(R: Report, X: CK):
    R.h1("Chương 4. CK2 – MTD lai vòng kín trên mạng giả lập")
    R.h2("4.1 Thiết kế mạng giả lập")
    R.para("Mạng dùng đúng đồ thị tấn công 3-layer THARM của bài báo chính theo Definition 2 (8 VM, lối vào A, mục tiêu "
           "V8), với hệ điều hành, dịch vụ, CVE và host như bài báo (đã tái lập ở giữa kỳ, mô-đun tharm.py). Xác suất "
           "khai thác thành công một VM trong một bước = λ·ASP(VM), trong đó ASP tính theo THARM và **thay đổi** khi "
           "diversity đổi hệ điều hành của VM. Bảy VM V1–V7 mỗi VM chạy cổng IoT của một thiết bị N-BaIoT (Bảng dưới); "
           "lưu lượng mỗi bước (≈ 1 s, 100 gói/VM) được **phát lại** từ dữ liệu test thật: benign khi VM sạch, đoạn tấn "
           "công khi VM đã bị chiếm (bot đang quét/flood). Bộ phát hiện trên mỗi VM là bộ phát hiện **thật** của CK1 "
           "(điểm V1 int8 và cờ nguồn mới, seed 42), giữ trạng thái cửa sổ trượt qua ranh giới benign → tấn công.")
    cf = X.c2conf.copy()
    cf["rec"] = cf.device.map(blind_recall(X))
    cf["device"] = cf.device.map(lambda d: SHORT.get(d, d))
    cf["rec"] = cf.rec.map(lambda x: f"{x:.2f}")
    cf.columns = ["VM", "Thiết bị", "ws*", "n", "k*", "xác nhận V1", "xác nhận V3", "recall tcp/udp của V1"]
    R.table(cf, "Gán VM ↔ thiết bị và cấu hình bộ phát hiện (seed 42); cột cuối: recall flood tcp/udp nhỏ hơn của "
                "V1 int8 trên test của thiết bị (V3 = 1,00 ở mọi thiết bị)", font=9)
    R.h2("4.2 Kẻ tấn công, MTD và chi phí")
    R.bullets([
        "**Kẻ tấn công:** mỗi bước, từ lối vào A và mọi VM đã chiếm, thử khai thác từng VM kề chưa chiếm. Chiếm được V8 "
        "trong 400 bước → tấn công thành công. Bot trên VM đã chiếm đổi hoạt động mỗi 20 bước. **Hỗn hợp:** chọn ngẫu "
        "nhiên trong 10 loại tấn công của thiết bị; **né tránh:** chỉ dùng flood tcp/udp giả mạo nguồn – đúng điểm mù "
        "của AE giữa kỳ.",
        "**Cảnh báo:** VM có ≥ 1 cửa sổ cảnh báo trong bước. MTD sự kiện chỉ kích hoạt khi cảnh báo kéo dài `xác nhận` "
        "bước liên tiếp; số bước xác nhận chọn trên benign DSopt sao cho không có kích hoạt giả (cùng nguyên tắc ws*), "
        "có cooldown 5 bước mỗi VM.",
        "**Kỹ thuật MTD:** S = shuffle dạng **hoán đổi vị trí** (VM đổi host và đổi vị trí mạng với một VM ở host khác; "
        "cả hai VM bị di trú nên mỗi VM đang bị chiếm mất chỗ đứng với xác suất 0,5 và cùng ngừng phục vụ), D = diversity "
        "(đổi sang OS dự phòng – ASP của VM thay đổi theo THARM – tái tạo ảnh hệ thống, xóa chỗ đứng), SD = cả hai (mặc "
        "định).",
        "**Chính sách:** không MTD; time-based luân phiên V1…V7 mỗi T bước (T ∈ {1, 2, 3, 5, 8, 12, 20, 35, 60, 100} – "
        "vẽ đường chi phí – an ninh); time-based nhắm VM trung tâm nhất (Eq. 8 của bài báo); event-based (V1 hoặc V3); "
        "lai = event + time-based (T = 20, 60); lai V3 T = 60 chỉ S hoặc chỉ D.",
        "**Chi phí:** số lần MTD / 100 bước; VM được MTD ngừng phục vụ 2 bước; \"MTD lãng phí\" = MTD trên VM sạch.",
        "**Chỉ số an ninh:** ASR = tỉ lệ lần chạy kẻ tấn công chiếm được V8 (KTC 95% Wilson); thời gian lộ diện = tổng "
        "số VM-bước đang bị chiếm / 100 bước; thời gian bot lưu trú; độ trễ phát hiện.",
        "300 lần chạy Monte Carlo cho mỗi (chính sách, kẻ tấn công), **cùng chuỗi seed** cho mọi chính sách. So sánh với "
        "time-based ở **cùng số lần MTD** bằng nội suy tuyến tính theo log(số move) trên đường time-based.",
    ])
    R.para("Mọi hằng số thời gian (λ = 0,05, downtime, cooldown, 100 gói/bước…) là **giả định** ghi trong EmuConfig; kết "
           "quả dùng để so sánh tương đối các chính sách, không để dự báo thời gian thật.")
    R.para("**Lưu ý mô hình (sự cố khi chạy):** bản đầu tiên dùng phép shuffle của giữa kỳ (tổng quát hóa ví dụ mục 4.2: "
           "VM chuyển sang host đích nhận cạnh vào từ các nút đang tới được VM trên host đó). Phép này đúng cho một bước "
           "phân tích tĩnh nhưng suy biến khi áp dụng lặp lại ngẫu nhiên: host trống không còn nguồn nên đồ thị bị **cắt "
           "vĩnh viễn A→V8** (kiểm tra: 60/60 lần chạy event V1 bị cắt sau trung bình 29 bước – ASR = 0 là do mô hình chứ "
           "không do bộ phát hiện); còn ngữ nghĩa \"cạnh vào theo topology gốc của host\" lại tạo **đường tắt** từ A. Vì "
           "vậy mạng giả lập dùng shuffle dạng hoán đổi vị trí (đồ thị sau mỗi shuffle đẳng cấu với trước – độ khó cơ sở "
           "không đổi, MTD chỉ có tác dụng qua việc bot mất chỗ đứng hoặc bị dời chỗ). Tiêu chí CK-RQ5 giữ nguyên; chi tiết "
           "trong NHAT_KY_CK.md.")
    R.h2("4.3 Kết quả")
    sel = ["none", "time T=5", "time T=20", "time T=60", "time-central T=20", "event V1", "event V3", "hybrid V1 T=20",
           "hybrid V3 T=20", "hybrid V1 T=60", "hybrid V3 T=60", "hybrid V3 T=60 [S]", "hybrid V3 T=60 [D]"]
    rows = []
    for att in ("mixed", "evasive"):
        d = X.c2[X.c2.attacker == att].set_index("policy")
        for p in sel:
            if p in d.index:
                r = d.loc[p]
                rows.append(["hỗn hợp" if att == "mixed" else "né tránh", p, f"{r.asr:.3f} [{r.asr_lo:.2f}; {r.asr_hi:.2f}]",
                             f"{r.moves_per_100:.2f}", f"{r.wasted_per_100:.2f}", f"{r.exposure_per_100:.1f}",
                             f(r.detect_delay_mean, 1)])
    R.table(pd.DataFrame(rows, columns=["Kẻ tấn công", "Chính sách", "ASR [KTC95]", "MTD/100", "Lãng phí/100",
                                        "Lộ diện/100", "Trễ phát hiện"]),
            "CK2 – kết quả 300 lần chạy mỗi cấu hình (chọn lọc; đầy đủ trong results/tables/ck2_policies.csv)", font=8,
            col_widths_cm=[1.9, 3.6, 3.0, 1.6, 1.8, 1.8, 1.9])
    R.figure(X.F / "fig_ck2_asr_vs_cost.png", "CK2 – tỉ lệ chiếm V8 theo chi phí MTD: đường time-based và các chính "
                                             "sách có bộ phát hiện", width_cm=16)
    s = X.c2same
    rows = []
    for _, r in s.iterrows():
        if r.policy.startswith(("hybrid", "event")):
            rows.append(["hỗn hợp" if r.attacker == "mixed" else "né tránh", r.policy, f"{r.moves_per_100:.2f}",
                         f"{r.asr:.3f}", f"{r.asr_time_same_moves:.3f}", f"{100 * r.rel_reduction:+.0f}%",
                         f"{r.exposure_per_100:.1f}"])
    R.table(pd.DataFrame(rows, columns=["Kẻ tấn công", "Chính sách", "MTD/100", "ASR", "ASR time-based cùng số MTD",
                                        "Giảm tương đối", "Lộ diện/100"]),
            "So với time-based ở cùng ngân sách số lần MTD", font=8, col_widths_cm=[1.9, 3.4, 1.6, 1.5, 3.2, 2.0, 2.0])
    out = trace_figure(X, X.F / "fig_ck2_trace.png")
    R.figure(out, "Vết thời gian của một lần chạy (kẻ tấn công né tránh, cùng seed): lai V1 và lai V3", width_cm=16)
    R.h2("4.4 Thảo luận")
    P = X.c2.set_index(["attacker", "policy"])

    def g(att, pol, col="asr"):
        return P.loc[(att, pol), col] if (att, pol) in P.index else float("nan")

    S = X.c2same.set_index(["attacker", "policy"])
    tb = X.c2[(X.c2.attacker == "evasive") & X.c2.policy.str.match(r"^time T=")].sort_values("period")
    useless = tb[tb.asr >= 0.99]
    t_min = int(useless.period.min()) if len(useless) else None
    t1 = tb[tb.period == 1].iloc[0]
    blind = [r.vm for r in X.c2conf.itertuples() if blind_recall(X).get(r.device, 1.0) < 0.5]
    s_only, d_only, sd = (g("evasive", "hybrid V3 T=60 [S]"), g("evasive", "hybrid V3 T=60 [D]"),
                          g("evasive", "hybrid V3 T=60"))
    tech = (f"**Kỹ thuật:** với lai V3 T = 60 (né tránh), chỉ shuffle {s_only:.3f}, chỉ diversity {d_only:.3f}, kết hợp "
            f"S+D {sd:.3f}. ")
    if d_only <= sd + 0.01 and s_only > sd + 0.1:
        tech += ("Trong vòng kín, **diversity làm gần như toàn bộ việc**: tái tạo ảnh hệ thống xóa chắc chắn chỗ đứng vừa "
                 "bị phát hiện; shuffle (hoán đổi vị trí) chỉ xóa với xác suất 0,5 và còn có thể dời VM bị chiếm tới gần "
                 "mục tiêu, nên một mình nó gần như vô dụng. Kết luận \"kết hợp tốt hơn đơn lẻ\" của bài báo (đánh giá tĩnh "
                 "theo chỉ số rủi ro) **không** lặp lại được ở đây: S+D không tốt hơn D đơn lẻ mà tốn thêm downtime cho VM "
                 "đối tác.")
    else:
        tech += "Kết hợp S+D được so với từng kỹ thuật đơn lẻ ở cùng chính sách kích hoạt."
    R.bullets([
        f"**Không MTD và time-based:** không MTD, kẻ tấn công chiếm V8 ở {g('evasive', 'none'):.0%} số lần chạy. MTD "
        f"luân phiên mù chỉ có tác dụng khi rất dày: T = 1 (≈ {t1.moves_per_100:.0f} MTD/100 bước) còn ASR {t1.asr:.2f}"
        + (f", từ T = {t_min} trở lên ASR ≥ 0,99" if t_min else "") + ". Lý do: mỗi VM chỉ được làm mới mỗi 7·T bước, "
        "trong khi bot cần ≈ 1/(λ·ASP) ≈ 20 bước để nhảy một bước – nhịp luân phiên chậm hơn nhịp lây lan. Nhắm VM trung "
        f"tâm (Eq. 8) T = 20 cũng không khá hơn ({g('evasive', 'time-central T=20'):.2f} so với "
        f"{g('evasive', 'time T=20'):.2f}).",
        f"**Kẻ tấn công né tránh:** V1 int8 mù flood tcp/udp ở {', '.join(blind) if blind else '–'} (recall < 0,5, mục "
        f"4.1), nên event V1 vẫn để mất V8 ở {g('evasive', 'event V1'):.0%} số lần chạy (lai T = 60: "
        f"{g('evasive', 'hybrid V1 T=60'):.0%}) – bot đi qua các VM mù, còn các lần MTD sự kiện chỉ trúng ở VM V1 thấy "
        f"được; event V3 đưa ASR về {g('evasive', 'event V3'):.3f} (lai T = 60: {g('evasive', 'hybrid V3 T=60'):.3f}). "
        f"Thời gian lộ diện giảm {g('evasive', 'hybrid V1 T=60', 'exposure_per_100'):.1f} → "
        f"{g('evasive', 'hybrid V3 T=60', 'exposure_per_100'):.1f} VM-bước/100 bước, bot lưu trú "
        f"{g('evasive', 'hybrid V1 T=60', 'dwell_mean'):.1f} → {g('evasive', 'hybrid V3 T=60', 'dwell_mean'):.2f} bước. "
        "Đây là bằng chứng trực tiếp cho câu hỏi của CK2: **lỗ hổng của bộ phát hiện truyền thẳng thành lỗ hổng của MTD "
        "vòng kín**, và vá bộ phát hiện (NR) vá luôn MTD.",
        f"**Kẻ tấn công hỗn hợp:** V1 bắt tốt 8/10 loại nên khoảng cách nhỏ hơn: lai T = 60 V1 "
        f"{g('mixed', 'hybrid V1 T=60'):.3f} so với V3 {g('mixed', 'hybrid V3 T=60'):.3f} – phần V1 để lọt là các lần bot "
        "đang flood tcp/udp đúng lúc đi qua VM mù.",
        f"**Cùng ngân sách:** ở cùng số MTD với lai V3 T = 60, time-based nội suy có ASR "
        f"{S.loc[('evasive', 'hybrid V3 T=60'), 'asr_time_same_moves']:.2f} (né tránh) và "
        f"{S.loc[('mixed', 'hybrid V3 T=60'), 'asr_time_same_moves']:.2f} (hỗn hợp), so với "
        f"{g('evasive', 'hybrid V3 T=60'):.3f} và {g('mixed', 'hybrid V3 T=60'):.3f}: MTD định hướng bởi cảnh báo dùng "
        f"từng lần move hiệu quả hơn hẳn MTD luân phiên mù. Phần lớn MTD sự kiện là đúng chỗ (lãng phí "
        f"{g('evasive', 'event V3', 'wasted_per_100'):.1f} trên {g('evasive', 'event V3', 'moves_per_100'):.1f} MTD/100 "
        "bước, do FPR của NR).",
        tech,
    ])


def blind_recall(X: CK) -> dict:
    """recall tcp/udp (nhỏ hơn) của V1 int8 seed 42 theo thiết bị – điểm mù mà kẻ tấn công né tránh khai thác."""
    r = X.c1runs[(X.c1runs.seed == 42) & (X.c1runs.config == "V1int8")].set_index("device")
    return r[["rec:gafgyt/tcp", "rec:gafgyt/udp"]].min(axis=1).to_dict()


# ============================================================================ CK3
def ch5_ck3(R: Report, X: CK):
    R.h1("Chương 5. CK3 – Học liên kết thay cho huấn luyện tập trung")
    R.h2("5.1 Thiết lập")
    m = X.c3meta
    R.bullets([
        "**Client:** 9 gateway, mỗi gateway giữ benign DStrn/DSopt của thiết bị mình (cùng chia dữ liệu giữa kỳ); "
        "**scaler và ngưỡng (tr*, ws*) tính cục bộ**, chỉ trọng số AE được chia sẻ.",
        "**Model:** AE kiến trúc Meidan (36.876 tham số) – cùng kiến trúc với B1 \"model chung + chuẩn hóa/ngưỡng riêng\" "
        "của giữa kỳ (huấn luyện tập trung), là mốc so sánh cho CK-RQ6(a).",
        "**Huấn luyện:** tối đa 40 vòng, mỗi vòng mọi client chạy 1 epoch cục bộ (Adam, lr và batch như giữa kỳ, trạng thái "
        "Adam khởi tạo lại mỗi vòng), máy chủ gộp trọng số. Dừng sớm theo val loss trung bình có trọng số trên DSopt của "
        "các client trung thực (patience 6), lấy trọng số của vòng tốt nhất.",
        "**Cách gộp:** FedAvg (trung bình theo số mẫu, McMahan et al., 2017); median theo từng tọa độ; trimmed-mean bỏ 1 "
        "giá trị lớn nhất và nhỏ nhất mỗi tọa độ (Yin et al., 2018).",
        "**Kịch bản:** không tấn công; client Provision_PT_737E độc hại kiểu **đầu độc dữ liệu** (trộn mẫu tấn công của "
        "chính nó vào tập train benign với tỉ lệ 1:1, để AE học cả tấn công là \"bình thường\"); hoặc **khuếch đại cập "
        "nhật** (gửi Δ × 9 và khai man số mẫu bằng tổng của cả mạng để chiếm trọng số FedAvg – kiểu model replacement).",
        f"3 cách gộp × 3 kịch bản × 5 seed = 45 lần chạy. Mỗi bản cập nhật {int(m.bytes_per_model.iloc[0]) / 1024:.1f} KB "
        "(float32).",
        "Đánh giá: mỗi client đánh giá model cuối trên test cục bộ như giữa kỳ; báo cáo macro-F1 trung bình của **8 client "
        "trung thực** (bỏ client chỉ định độc hại ở mọi kịch bản để so sánh cùng tập thiết bị).",
    ])
    R.h2("5.2 Kết quả")
    s = X.c3.copy()
    lab = {"fedavg": "FedAvg", "median": "Median", "trimmed": "Trimmed-mean"}
    att = {"none": "không", "data": "đầu độc dữ liệu", "boost": "khuếch đại ×9"}
    rows = [[lab[r.aggregator], att[r.attack], f"{r.honest_macro_f1_mean:.4f} ± {r.honest_macro_f1_ci95:.4f}",
             f(r.honest_tpr_mean), f(r.honest_fpr_mean), f(r.all9_macro_f1_mean), f(r.malicious_client_macro_f1),
             f"{r.rounds_mean:.1f}", f"{r.best_val_median:.3g}", f"{r.comm_mb_mean:.1f}"] for _, r in s.iterrows()]
    R.table(pd.DataFrame(rows, columns=["Gộp", "Tấn công", "macro-F1 8 client ± KTC95", "TPR", "FPR", "macro-F1 9",
                                        "Client độc hại", "Vòng", "Val loss", "Truyền MB"]),
            "CK3 – kết quả học liên kết (5 seed; val loss = trung vị val loss tốt nhất của client trung thực, chỉ báo "
            "sức khỏe model)", font=8, col_widths_cm=[1.8, 2.1, 3.0, 1.2, 1.2, 1.4, 1.5, 1.0, 1.5, 1.3])
    cen = X.c3cen
    R.para(f"Huấn luyện tập trung cùng kiến trúc (giữa kỳ B1) đạt macro-F1 {cen.centralized_macro_f1_9:.4f} (9 thiết bị); "
           f"FedAvg không tấn công đạt {cen.fedavg_none_macro_f1_9:.4f} (Δ = {cen.delta_fedavg_minus_central:+.4f} ± "
           f"{cen.delta_ci95:.4f}).")
    d = X.c3delta.copy()
    d["aggregator"] = d.aggregator.map(lab)
    d["attack"] = d.attack.map(att)
    d = d[["aggregator", "attack", "delta_mean", "delta_ci95", "delta_min", "delta_max"]]
    d.columns = ["Gộp", "Tấn công", "Δ macro-F1 TB", "KTC95", "Δ nhỏ nhất", "Δ lớn nhất"]
    R.table(d, "Mức thay đổi macro-F1 của 8 client trung thực khi có client độc hại (so với cùng cách gộp, không tấn "
               "công, ghép theo seed)", font=9, decimals=4)
    R.figure(X.F / "fig_ck3_fl_macro_f1.png", "CK3 – macro-F1 của 8 client trung thực theo cách gộp và kịch bản", width_cm=14)
    R.figure(X.F / "fig_ck3_fl_convergence.png", "CK3 – hội tụ (val loss của client trung thực, seed 42)", width_cm=16)
    pdv = X.c3dev.copy()
    pdv.index = [SHORT.get(i, i) for i in pdv.index]
    pdv = pdv.reset_index().rename(columns={"index": "Thiết bị", "fedavg": "FedAvg", "median": "Median",
                                            "trimmed": "Trimmed", "centralized": "Tập trung (B1)"})
    R.table(pdv, "macro-F1 theo thiết bị khi không tấn công (TB 5 seed)", font=9, decimals=4)
    R.h2("5.3 Thảo luận")
    rl = pd.read_csv(X.T / "runs_long.csv")
    ntr = rl[(rl.exp == "E1_baseline") & (rl.seed == 42)].set_index("device").n_train
    raw_mb = float(ntr.sum() * 115 * 4 / 1e6)
    fed = X.c3[(X.c3.aggregator == "fedavg") & (X.c3.attack == "none")].iloc[0]
    worst_dev = (X.c3dev["fedavg"] - X.c3dev["centralized"]).idxmin()
    gap = float((X.c3dev["fedavg"] - X.c3dev["centralized"]).min())
    dl = X.c3delta.set_index(["aggregator", "attack"]).delta_mean
    R.bullets([
        f"**FL so với tập trung:** chênh lệch tập trung ở vài thiết bị có hành vi khác hẳn số đông (lớn nhất "
        f"{SHORT.get(worst_dev, worst_dev)}, Δ {gap:+.3f}): với dữ liệu non-IID, trung bình trọng số kéo model về phía "
        "đa số; huấn luyện tập trung xáo trộn dữ liệu nên mỗi batch đã \"thấy\" mọi thiết bị. Scaler và ngưỡng cục bộ "
        "bù được một phần (như kết quả B1 của giữa kỳ).",
        robust_cost_text(X),
        poison_text(X, dl),
        f"**Chi phí truyền:** mỗi client gửi và nhận {int(fed.bytes_per_model) / 1024:.0f} KB mỗi vòng; cả mạng truyền "
        f"≈ {fed.comm_mb_mean:.0f} MB cho {fed.rounds_mean:.0f} vòng, so với ≈ {raw_mb:.0f} MB benign DStrn (float32) phải gom "
        "về nếu huấn luyện tập trung – và quan trọng hơn, dữ liệu mạng thô không rời gateway.",
        "**Giới hạn của phép thử:** chỉ 1 client độc hại, 2 kiểu tấn công đơn giản, không có differential privacy hay "
        "secure aggregation; trọng số vẫn có thể rò rỉ thông tin về lưu lượng.",
    ])


def robust_cost_text(X: CK) -> str:
    """Cái giá của gộp bền vững khi KHÔNG có tấn công (non-IID): so macro-F1 trung thực và theo thiết bị."""
    S = X.c3.set_index(["aggregator", "attack"]).honest_macro_f1_mean
    fa, me, tr = S.get(("fedavg", "none")), S.get(("median", "none")), S.get(("trimmed", "none"))
    d = (X.c3dev["median"] - X.c3dev["fedavg"]).sort_values()
    worst = [f"{SHORT.get(k, k)} {v:+.3f}" for k, v in d.items() if v < -0.02][:3]
    if me is None or fa is None or me >= fa - 0.01:
        return (f"**Gộp bền vững khi không tấn công:** median {me:.4f}, trimmed-mean {tr:.4f} so với FedAvg {fa:.4f} – "
                "gần như không mất độ chính xác.")
    return (f"**Cái giá của gộp bền vững:** khi không có tấn công, median ({me:.4f}) và trimmed-mean ({tr:.4f}) thấp hơn "
            f"FedAvg ({fa:.4f}), chủ yếu ở {', '.join(worst) if worst else 'vài thiết bị'} (median − FedAvg). Với dữ liệu "
            "non-IID, cập nhật của thiết bị khác số đông bị coi như \"ngoại lai\" và bị cắt bỏ – đúng là thứ gộp bền vững "
            "được thiết kế để làm, nhưng ở đây nó cắt cả client trung thực.")


def poison_text(X: CK, dl) -> str:
    """Thảo luận đầu độc dựa trên số liệu: macro-F1 phía client có thể che khuất việc model bị phá hủy."""
    V = X.c3.set_index(["aggregator", "attack"]).best_val_median
    nan = float("nan")

    def g(k):
        return dl.get(k, nan)

    ratio = {a: V.get((a, "boost"), nan) / V.get((a, "none"), nan) for a in ("fedavg", "median", "trimmed")}
    D = X.c3delta.set_index(["aggregator", "attack"])
    lo, hi = D.loc[("fedavg", "boost"), "delta_min"], D.loc[("fedavg", "boost"), "delta_max"]
    m = X.c3meta[(X.c3meta.aggregator == "fedavg") & (X.c3meta.attack == "boost")]
    t = (f"**Đầu độc dữ liệu** của 1/9 client thay đổi macro-F1 rất ít (FedAvg {g(('fedavg', 'data')):+.4f}, median "
         f"{g(('median', 'data')):+.4f}, trimmed-mean {g(('trimmed', 'data')):+.4f}): mẫu tấn công của một client bị pha "
         "loãng bởi 8 client benign. ")
    if ratio["fedavg"] > 100:
        t += (f"**Khuếch đại ×9** phá hủy model FedAvg: val loss gấp {_mag(ratio['fedavg'])} lần so với không tấn công, dừng "
              f"sớm sau trung bình {m.rounds_run.mean():.0f} vòng với vòng tốt nhất ≈ {m.best_round.mean():.0f}. Nhưng macro-F1 "
              f"của client trung thực **không giảm đều** mà dao động theo seed từ {lo:+.3f} đến {hi:+.3f} (TB "
              f"{g(('fedavg', 'boost')):+.3f}): ngưỡng mean+std và ws* được chọn lại cục bộ trên benign, nên một model hỏng "
              "(lỗi tái tạo ≈ độ lớn véc-tơ đặc trưng) thành thước đo \"khoảng cách tới benign\" – có seed nó còn bắt được "
              "flood tcp/udp mà AE học tốt bỏ sót (đúng nguyên nhân gốc ở CK1), có seed thì kém đi. Median và trimmed-mean "
              f"giữ model lành (val loss gấp {ratio['median']:.2g} và {ratio['trimmed']:.2g} lần; Δ macro-F1 "
              f"{g(('median', 'boost')):+.4f} và {g(('trimmed', 'boost')):+.4f}). Bài học: **macro-F1 phía client không phải "
              "chỉ báo sức khỏe của model liên kết** – máy chủ cần giám sát val loss/độ lớn cập nhật. Theo tiêu chí chốt "
              "trước (FedAvg phải giảm trung bình > 0,05 ở cả hai kịch bản) thì CK-RQ6(b) không đạt; em giữ nguyên tiêu chí "
              "và báo cáo hiện tượng.")
    else:
        t += (f"Khuếch đại cập nhật ×9 kèm khai man số mẫu làm FedAvg thay đổi {g(('fedavg', 'boost')):+.4f}, median "
              f"{g(('median', 'boost')):+.4f}, trimmed-mean {g(('trimmed', 'boost')):+.4f} (val loss FedAvg gấp "
              f"{ratio['fedavg']:.2g} lần). Quy tắc quyết định per-client tự bù một phần cho model bị lệch, nên macro-F1 nhạy "
              "kém hơn val loss.")
    return t


# giới hạn vòng của lần chạy hậu kiểm (lệnh trong docstring của ai/scripts/17_ck3_fl.py: --rounds 120)
POSTHOC_MAX_ROUNDS = 120


def ck3_posthoc(R: Report, X: CK) -> None:
    """Mục 5.4 – hậu kiểm số vòng (không thuộc tiêu chí chốt trước)."""
    if X.c3ph is None or X.c3ph.empty:
        return
    ph = X.c3ph
    R.h2("5.4 Hậu kiểm: chạy FedAvg nhiều vòng hơn (post-hoc)")
    R.para("Ở 40 vòng chốt trước, val loss của FedAvg vẫn đang giảm khi hết vòng. Để biết khoảng cách với huấn luyện tập "
           f"trung có phải chỉ do chưa hội tụ hay không, em chạy thêm FedAvg không tấn công với giới hạn "
           f"{POSTHOC_MAX_ROUNDS} vòng (vẫn dừng sớm khi val loss hết giảm, patience 6) trên {len(ph)} seed. Phần này là **hậu kiểm**, thêm sau khi thấy kết quả, "
           "không dùng để đánh giá tiêu chí.")
    rows = [[int(r.seed), int(r.rounds_run), int(r.best_round), f(r.base40_honest_macro_f1), f(r.honest_macro_f1),
             f(r.base40_macro_f1_9), f(r.macro_f1_9), f(r.centralized_macro_f1_9)] for _, r in ph.iterrows()]
    R.table(pd.DataFrame(rows, columns=["Seed", "Vòng chạy", "Vòng tốt nhất", "8 trung thực – 40 vòng",
                                        "8 trung thực – hậu kiểm", "9 thiết bị – 40 vòng", "9 thiết bị – hậu kiểm",
                                        "9 thiết bị – tập trung"]),
            "Hậu kiểm số vòng của FedAvg không tấn công (macro-F1)", font=8)
    if X.c3phdev is not None:
        d = X.c3phdev.copy()
        d.index = [SHORT.get(i, i) for i in d.index]
        d = d.reset_index().rename(columns={"index": "Thiết bị", "posthoc": "FedAvg hậu kiểm", "base40": "FedAvg 40 vòng",
                                            "centralized": "Tập trung"})
        R.table(d, "Hậu kiểm theo thiết bị (TB các seed hậu kiểm)", font=9, decimals=4)
    gain = float((ph.honest_macro_f1 - ph.base40_honest_macro_f1).abs().max())
    gap = float(ph.delta_vs_central.mean())
    lag = []
    if X.c3phdev is not None:
        dd = (X.c3phdev.posthoc - X.c3phdev.centralized).sort_values()
        lag = [SHORT.get(k, k) for k, v in dd.items() if v < -0.05]
    R.para(f"Mô hình dừng sớm ở vòng {', '.join(str(int(x)) for x in ph.rounds_run)} (val loss hết giảm), nhưng macro-F1 "
           f"của 8 client trung thực thay đổi nhiều nhất {gain:.4f} so với 40 vòng; giá trị 9 thiết bị dao động chỉ vì "
           "quyết định của client PT-737E lật giữa hai mức (quy tắc ws* chọn để FPR = 0 trên DSopt rất nhạy). Khoảng cách "
           f"trung bình với tập trung vẫn là {gap:+.4f}, tập trung ở {', '.join(lag) or 'vài thiết bị'} (Bảng trên). "
           + ("Như vậy phần lớn khoảng cách là do số vòng chốt trước quá ít." if abs(gap) <= 0.03 else
              "Như vậy khoảng cách không chỉ do số vòng mà chủ yếu do dữ liệu non-IID giữa các gateway."))
