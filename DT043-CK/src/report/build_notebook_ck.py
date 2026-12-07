"""Sinh DT043-CK/src/DT043_CK_walkthrough.ipynb rồi chạy toàn bộ bằng nbclient (kernel = .venv).

Chạy tại DT043-CK/src (sau khi đã có kết quả CK1–CK3 và gói triển khai V3):
    .venv\\Scripts\\python report/build_notebook_ck.py
"""
import sys
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "DT043_CK_walkthrough.ipynb"
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip("\n")))


md("""
# DT043-CK – Bài cuối kỳ: bắt flood giả mạo nguồn, MTD lai vòng kín, học liên kết (notebook trình bày)

**Hoàng Thanh Trà · MSSV 1150080120 · 11_ĐHCNPM_2**

Notebook đi lại phần **nâng cấp cuối kỳ** bằng đúng mã nguồn trong `ai/src/nbaiot` (không viết lại thuật toán):

1. Nguyên nhân gốc của lỗi tcp/udp giữa kỳ – tính trực tiếp trên dữ liệu
2. Bộ đếm độ mới nguồn (NR): chọn `k*` trên DSopt, chạy trên test
3. V3 = V1 int8 + NR bằng chính model int8 đã lưu (seed 42) – tái tạo số liệu của ma trận
4. Kết quả chính thức CK1 (9 thiết bị × 5 seed), kiểm định, chi phí edge
5. CK2 – mạng giả lập: chạy vài chục lần trực tiếp, rồi kết quả chính thức 300 lần/cấu hình
6. CK3 – học liên kết: minh họa cách gộp, kết quả chính thức
7. Đối chiếu 6 tiêu chí chốt trước
8. Demo API backend (gói V3, mô phỏng MTD)

**Cách chạy:** chọn kernel `.venv` (Python 3.11), chạy từ trên xuống. Phần 1–3, 5, 8 chạy thật (≈ 2–4 phút);
phần 4, 6, 7 đọc kết quả đã lưu trong `results/` (chạy lại bằng `ai/scripts/13–19`).
""")

code(r"""
import json, os, sys, time
from pathlib import Path

ROOT = Path.cwd()
while not (ROOT / "ai" / "src" / "nbaiot").exists():
    ROOT = ROOT.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "ai" / "src"))
sys.path.insert(0, str(ROOT))
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

import numpy as np
import pandas as pd
from IPython.display import Image, display, Markdown
pd.set_option("display.max_columns", 30, "display.width", 170, "display.precision", 4)
T, FIG = ROOT / "results" / "tables", ROOT / "results" / "figures"
print("Thư mục dự án:", ROOT)
""")

md("""
## 1. Nguyên nhân gốc: flood tcp/udp giả mạo IP nguồn

`H_L0.01_weight` = "số gói" (suy giảm theo thời gian, λ = 0,01 ≈ 100 s) đã thấy từ IP nguồn của gói hiện tại.
Giá trị ≈ 1 nghĩa là **IP nguồn chưa từng thấy**. Tính tỉ lệ gói "nguồn mới" (< 1,5) trên dữ liệu gốc của Ennio_Doorbell:
""")

code(r"""
from nbaiot.config import load_config
from nbaiot.data import load_device
from nbaiot.novelty import FRESH_COL, FRESH_THR

cfg = load_config("CK1")
DEV = "Ennio_Doorbell"
segs = load_device(ROOT / cfg["paths"]["processed"], DEV)
rate = {s: float((df[FRESH_COL] < FRESH_THR).mean()) for s, df in segs.items()}
rate = pd.Series(rate, name="% gói nguồn mới").mul(100).round(3).sort_values()
display(rate.to_frame())
tcp = segs["gafgyt/tcp"]
print(f"gafgyt/tcp: {len(tcp):,} dòng nhưng chỉ {len(tcp.drop_duplicates()):,} vector khác nhau")
""")

md("""
Một gói "nguồn mới" là hợp lệ (gói đầu của một luồng benign), nên AE tái tạo tốt và bỏ qua. Nhưng một **chuỗi dài**
gói nguồn mới thì benign không bao giờ có → NR đếm theo tốc độ.

## 2. Bộ đếm độ mới nguồn (NR)

`f_t = 1[H_L0.01_weight < 1,5]`, NR cảnh báo khi `Σ f` trong `n = 100` gói gần nhất ≥ `k*`;
`k*` = max trên benign DSopt + 1 (FPR = 0 trên DSopt), không dùng dữ liệu tấn công.
""")

code(r"""
from nbaiot.pipeline import load_split
from nbaiot.novelty import fresh_threshold_scaled, fresh_flags, calibrate_k, aligned_decisions, evaluate_decisions

SEED = 42
dd = load_split(cfg, DEV, SEED)
thr_f = fresh_threshold_scaled(dd.scaler)
k, opt_fpr = calibrate_k(fresh_flags(dd.opt, thr_f), n=100)
print(f"{DEV}: ngưỡng cờ trong không gian z-score = {thr_f:.3f}; k* = {k} (FPR trên DSopt = {opt_fpr})")
fl = {s: fresh_flags(x, thr_f) for s, x in dd.test.items()}
nr_only = {s: aligned_decisions(None, 1, f, 100, k, mode="nr") for s, f in fl.items()}
r = evaluate_decisions(nr_only)
print(f"NR một mình: TPR={r['tpr']:.4f}  FPR={r['fpr']:.4f}")
pd.Series(r["recall_per_attack"], name="recall NR").round(4).to_frame().T
""")

md("""
## 3. V3 = V1 int8 + NR với model int8 đã lưu (seed 42)

Dùng `artifacts/models/CK1/<thiết bị>/v1_int8.tflite` và ngưỡng đã hiệu chỉnh trong `v3_meta.json`, đánh giá trên **cùng
lưới vị trí** cho V1 int8 và V3, rồi so với số trong `results/raw/CK1/.../metrics.json` của ma trận.
""")

code(r"""
from nbaiot.quantize import TFLiteRunner

mdir = ROOT / "artifacts" / "models" / "CK1" / DEV
meta = json.loads((mdir / "v3_meta.json").read_text(encoding="utf-8"))
run = TFLiteRunner((mdir / "v1_int8.tflite").read_bytes())
ae = {s: run.mse(x) > meta["thr"] for s, x in dd.test.items()}
nr = meta["nr"]
res = {}
for mode, name in (("ae", "V1 int8"), ("or", "V3 = V1 int8 + NR")):
    dec = {s: aligned_decisions(ae[s], meta["ws"], fl[s], nr["n"], nr["k"], mode=mode) for s in dd.test}
    res[name] = evaluate_decisions(dec)
tab = pd.DataFrame({n: {k_: v[k_] for k_ in ("macro_f1", "tpr", "fpr")} | {"rec tcp": v["recall_per_attack"]["gafgyt/tcp"],
                    "rec udp": v["recall_per_attack"]["gafgyt/udp"]} for n, v in res.items()}).T
display(tab)
saved = json.loads((ROOT / "results/raw/CK1" / DEV / f"seed={SEED}" / "metrics.json").read_text(encoding="utf-8"))["result"]
print("Ma trận đã lưu:  V1 int8 macro-F1 =", round(saved["V1int8"]["macro_f1"], 4), "| V3 macro-F1 =", round(saved["V1int8+NR"]["macro_f1"], 4))
""")

md("## 4. Kết quả chính thức CK1 (9 thiết bị × 5 seed, cùng lưới đánh giá)")

code(r"""
c1 = pd.read_csv(T / "ck1_summary_by_config.csv")
display(c1[["label", "params", "macro_f1_mean", "macro_f1_ci95", "tpr_mean", "fpr_mean", "mcc_mean", "rec:gafgyt/tcp", "rec:gafgyt/udp"]])
display(Image(filename=str(FIG / "fig_ck1_recall_per_attack.png")))
""")

code(r"""
t = pd.read_csv(T / "ck1_stat_tests.csv")
display(t[["test", "alternative", "n", "mean_diff", "wins", "p", "p_holm"]])
dev = pd.read_csv(T / "ck1_per_device_macro_f1.csv").set_index("device")[["V1int8", "V1int8+NR", "IF", "V4int8"]]
display(dev)
""")

md("**Cái giá:** FPR của NR ở một số thiết bị (benign test có đợt nhiều nguồn mới dày hơn DSopt). Ablation cửa sổ n và chi phí edge:")

code(r"""
ab = pd.read_csv(T / "ck1_ablation_nr_window.csv")
display(ab[ab["mode"] == "or"][["n", "k", "tpr", "fpr", "macro_f1", "recall_tcp", "recall_udp"]])
b = pd.read_csv(ROOT / "results/raw/CK1_edge/bench.csv").groupby("loop")[["p50_us", "p95_us", "throughput_samples_s", "size_bytes", "nr_state_bytes"]].mean()
display(b)
print(f"NR thêm {b.loc['v1+nr', 'p95_us'] - b.loc['v1', 'p95_us']:.2f} µs vào p95 mỗi gói")
""")

md("""
## 5. CK2 – MTD lai vòng kín trên mạng giả lập

Topology THARM (Definition 2) của bài báo chính; V1–V7 phát lại lưu lượng thật của 7 thiết bị; bộ phát hiện thật (cờ V1 int8
và cờ nguồn mới của seed 42). Shuffle = hoán đổi vị trí với một VM ở host khác (đồ thị luôn đẳng cấu – phép shuffle tổng
quát hóa của giữa kỳ làm đứt vĩnh viễn A→V8 khi lặp lại, xem NHAT_KY_CK.md). Chạy trực tiếp 60 lần cho 3 chính sách với
**kẻ tấn công né tránh** (chỉ flood tcp/udp):
""")

code(r"""
from nbaiot.mtd.emulation import EmuConfig, Policy, load_streams, run_episode

st = load_streams(ROOT / "results/scores/CK1", ROOT / "results/raw/CK1")
cfg_e = EmuConfig()
rows = []
for pol in (Policy("time T=20", period=20), Policy("hybrid V1 T=60", period=60, detector="V1"),
            Policy("hybrid V3 T=60", period=60, detector="V3")):
    r = pd.DataFrame([run_episode(st, pol, cfg_e, np.random.default_rng([2026, i]), "evasive") for i in range(60)])
    rows.append({"chính sách": pol.name, "ASR": r.success.mean(), "MTD/100 bước": (r.moves / r.steps * 100).mean(),
                 "lộ diện/100": (r.exposure_vm_steps / r.steps * 100).mean()})
pd.DataFrame(rows).round(3)
""")

code(r"""
c2 = pd.read_csv(T / "ck2_vs_time_same_budget.csv")
display(c2.round(3))
display(Image(filename=str(FIG / "fig_ck2_asr_vs_cost.png")))
display(Image(filename=str(FIG / "fig_ck2_trace.png")))
""")

md("""
## 6. CK3 – Học liên kết

Ba cách gộp trên 9 cập nhật, trong đó 1 cập nhật bị khuếch đại ×9 (minh họa trên số giả):
""")

code(r"""
from nbaiot.fl import aggregate

rng = np.random.default_rng(0)
honest = [[rng.normal(1.0, 0.05, 4)] for _ in range(8)]
evil = [[np.full(4, 1.0 + 9 * 2.0)]]
for how in ("fedavg", "median", "trimmed"):
    w = [1] * 8 + [sum([1] * 8)]          # client độc hại còn khai man số mẫu
    print(f"{how:8s}", np.round(aggregate(honest + evil, w, how)[0], 3))
""")

code(r"""
c3 = pd.read_csv(T / "ck3_summary.csv")
display(c3[["aggregator", "attack", "honest_macro_f1_mean", "honest_macro_f1_ci95", "honest_tpr_mean", "honest_fpr_mean", "rounds_mean", "best_val_median", "comm_mb_mean"]])
display(pd.read_csv(T / "ck3_vs_centralized.csv"))
display(Image(filename=str(FIG / "fig_ck3_fl_macro_f1.png")))
""")

md("""
**Lưu ý:** với khuếch đại ×9, `best_val_median` của FedAvg tăng hàng trăm nghìn lần (≈ 5,7·10⁵, model bị phá hủy) nhưng macro-F1
phía client dao động theo seed – ngưỡng tr*/ws* chọn lại cục bộ biến model hỏng thành thước đo khoảng cách. Median và
trimmed-mean giữ val loss bình thường. Vì vậy máy chủ FL cần giám sát val loss/độ lớn cập nhật, không chỉ macro-F1.
""")

md("## 7. Đối chiếu 6 tiêu chí đã chốt trước (07/12/2026)")

code(r"""
crit = pd.read_csv(T / "ck_criteria_check.csv")
with pd.option_context("display.max_colwidth", 140):
    display(crit)
print(f"Đạt {int(crit['pass'].sum())}/{len(crit)}")
""")

md("""
## 8. Demo API backend: gói V3 và mô phỏng MTD

Dùng `TestClient` của FastAPI (không cần mở cổng), CSDL tạm.
""")

code(r"""
import tempfile
os.environ["DT043_DB"] = str(Path(tempfile.mkdtemp()) / "nb.sqlite3")
from fastapi.testclient import TestClient
from backend.app import main as be

with TestClient(be.app) as c:
    print(c.get("/api/health").json())
    r = c.post("/api/replay/Ennio_Doorbell", params={"segment": "gafgyt/tcp", "n": 2000}).json()
    print({k: r[k] for k in ("variant", "n_windows", "n_alarm_windows", "n_alarm_ae", "n_alarm_nr", "n_fresh", "nr_k", "alarm_reason")})
    r = c.post("/api/replay/Ennio_Doorbell", params={"segment": "benign", "n": 2000}).json()
    print({k: r[k] for k in ("n_windows", "n_alarm_windows", "n_alarm_ae", "n_alarm_nr")})
    for pol in ("hybrid_V1", "hybrid_V3"):
        e = c.get("/api/emulation", params={"policy": pol, "attacker": "evasive", "seed": 7}).json()
        print(pol, {k: e["summary"][k] for k in ("success", "t_target", "moves", "event_moves", "wasted_moves", "exposure_vm_steps")})
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"name": "python3", "display_name": "Python 3 (DT043 .venv)", "language": "python"},
                  "language_info": {"name": "python"}}
if "--no-exec" not in sys.argv:
    from nbclient import NotebookClient
    NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}}).execute()
nbf.write(nb, OUT)
print("đã ghi", OUT)
