"""Báo cáo cuối kỳ – Chương 6 (hệ thống), Chương 7 (tiêu chí, ánh xạ paper, giới hạn, kết luận), Phụ lục."""
from __future__ import annotations

import re

import pandas as pd

from chapters_results import Results
from ck_tracks import CK
from docx_helpers import Report


def n_tests(root) -> str:
    f = root / "results" / "pytest_ck.log"
    if not f.exists():
        return "(chưa chạy)"
    m = re.search(r"(\d+) passed", f.read_text(encoding="utf-8", errors="replace"))
    return m.group(1) if m else "(xem log)"


def ch6_system(R: Report, X: CK, root):
    R.h1("Chương 6. Hệ thống demo nâng cấp")
    R.h2("6.1 Gói triển khai V3 (AI → Backend)")
    R.para("ai/scripts/08_export_deploy.py (mặc định --exp CK1) xuất cho mỗi thiết bị: model.tflite (V1 int8), scaler.json "
           "và meta.json gồm ngưỡng tr*, ws*, danh sách 115 cột, SHA-256 của model và khối **nr** {col_index, raw_thr, n, k}. "
           "Backend kiểm tra SHA-256 và tính hợp lệ của khối nr (chỉ số cột trong [0, 115), n ≥ 1, 1 ≤ k ≤ n) – gói sai bị "
           "từ chối khi nạp. Bản giữa kỳ vẫn xuất được bằng --exp E4_light.")
    R.h2("6.2 Backend")
    R.bullets([
        "Bộ phát hiện tính cờ nguồn mới trên giá trị **gốc** (trước chuẩn hóa) và đếm trên min(t+1, n) gói gần nhất, nên "
        "cảnh báo NR có ngay từ đầu một lô phát lại; cảnh báo theo từng mẫu = AE (vote ws*) **hoặc** NR.",
        "Kết quả /api/detect và /api/replay có thêm: biến thể, số cảnh báo AE, số cảnh báo NR, số gói nguồn mới, n, k và "
        "lý do kích hoạt (AE / NR / AE+NR); hành động MTD ghi rõ \"[kích hoạt: …]\" vào CSDL.",
        "API mới **GET /api/emulation** (policy ∈ none, time, event_V1, event_V3, hybrid_V1, hybrid_V3; attacker ∈ mixed, "
        "evasive; period, technique, seed, horizon ≤ 1000) chạy một lần mô phỏng CK2 trên gói cờ đã nén "
        "(artifacts/emulation, nạp lười) và trả về vết thời gian: đồ thị, VM bị chiếm, cảnh báo, hành động MTD từng bước.",
        "GET /api/experiments?which=ck1|ck2|ck3|gk trả về bảng tổng hợp tương ứng; tham số lạ bị từ chối (422).",
    ])
    R.h2("6.3 Dashboard")
    R.para("Dashboard giữ các khung giữa kỳ (thiết bị & model, phát lại, biểu đồ MSE, cảnh báo, MTD) và bổ sung: (1) biểu "
           "đồ phát lại tách cảnh báo AE (nửa trên) và cảnh báo NR (nửa dưới); (2) khung **\"Mạng giả lập · MTD lai vòng "
           "kín (CK2)\"**: chọn chính sách, kẻ tấn công, chu kỳ, kỹ thuật, seed → vẽ đồ thị các host H1–H4 với VM, tô VM bị "
           "chiếm, cảnh báo, MTD; thanh trượt từng bước, nút phát và nhật ký sự kiện; (3) bộ chọn bảng thí nghiệm "
           "giữa kỳ / CK1 / CK2 / CK3. Tham số URL ?emu=hybrid_V3:evasive tự chạy mô phỏng khi tải trang (phục vụ quay video).")
    shot = root / "results" / "figures" / "demo_dashboard_ck.png"
    R.figure(shot, "Dashboard cuối kỳ: phát lại gafgyt/tcp với V3 (trên) và mô phỏng MTD lai vòng kín (dưới)", width_cm=15.5)
    R.h2("6.4 Kiểm thử")
    R.para(f"Toàn bộ bộ kiểm thử (ai/tests + backend/tests) gồm **{n_tests(root)} test, đều qua**. Phần thêm cho cuối kỳ: "
           "NR (bắt flood, im lặng với benign, k* đúng định nghĩa, căn lưới V3), nhóm đặc trưng và kích thước KitNET-lite, "
           "3 cách gộp FL và tính bền với 1 cập nhật bất thường, hồi quy lỗi reset optimizer FL, mô phỏng MTD (bộ phát hiện "
           "luồng khớp bản tính theo lô, kẻ tấn công né tránh lọt qua V1, đếm move time-based, shuffle hoán đổi giữ đồ thị "
           "đẳng cấu và không làm mất host vật lý); backend: NR bắt flood mà AE "
           "bỏ sót, im lặng với benign, cảnh báo theo từng mẫu, từ chối khối nr sai, API mô phỏng và kiểm tra tham số.")


def ch7_conclusion(R: Report, X: CK, G: Results):
    R.h1("Chương 7. Đối chiếu tiêu chí, ánh xạ với paper và kết luận")
    P2 = X.c2[X.c2.attacker == "evasive"].set_index("policy").asr

    def masud(pol: str) -> float:
        return float(P2.get(pol, float("nan")))

    R.h2("7.1 Đối chiếu tiêu chí đã chốt trước")
    c = X.crit.copy()
    c["Kết quả"] = c["pass"].map(lambda p: "ĐẠT" if bool(p) else "KHÔNG ĐẠT")
    c = c[["RQ", "criterion", "value", "Kết quả"]]
    c.columns = ["Mã", "Tiêu chí", "Giá trị đo", "Kết quả"]
    R.table(c, "Đối chiếu 6 câu hỏi (7 mục tiêu chí, CK-RQ6 tách a/b) cuối kỳ (results/tables/ck_criteria_check.csv)", font=8,
            col_widths_cm=[1.6, 4.6, 7.6, 2.2])
    R.para(f"Đạt {int(X.crit['pass'].sum())}/{len(X.crit)} mục tiêu chí. Như giữa kỳ, tiêu chí không đạt được giữ nguyên, "
           "không nới sau khi thấy kết quả; nguyên nhân được phân tích trong từng chương.")
    R.h2("7.2 Bảng ánh xạ với các bài báo")
    v3 = X.c1.loc["V1int8+NR"]
    b0 = G.summ.loc["E1_baseline"]
    R.table(pd.DataFrame([
        ["Meidan 2018 (N-BaIoT)", "AE per-device, tr* = mean+std, ws* nhỏ nhất FPR = 0; TPR 100%, FPR 0,007",
         f"Giữ nguyên quy tắc quyết định; giữa kỳ TPR {b0.tpr_mean:.3f}. V3 thêm NR: TPR {v3.tpr_mean:.3f}, "
         f"FPR {v3.fpr_mean:.4f}", "Tiến gần TPR của paper; FPR cùng bậc"],
        ["Mirsky 2018 (Kitsune)", "AfterImage (đặc trưng của N-BaIoT); KitNET: ensemble AE nhóm ≤ 10 đặc trưng",
         "Dùng ngữ nghĩa H_L0.01_weight cho NR; V4 KitNET-lite int8 (~2 nghìn tham số)", "Rút gọn có chọn lọc"],
        ["Masud 2025 (paper chính)", "THARM 8 VM, ASP; shuffle/diversity theo thời gian; S+D tốt nhất; không có detector",
         "Cùng topology, CVE, ASP; thêm lưu lượng thật, detector thật, kẻ tấn công động, MTD sự kiện/lai; so S, D, SD "
         f"(lai V3 T = 60, né tránh: S {masud('hybrid V3 T=60 [S]'):.2f} · D {masud('hybrid V3 T=60 [D]'):.2f} · SD "
         f"{masud('hybrid V3 T=60'):.2f})",
         "Mở rộng: vòng kín detector → MTD; \"S+D tốt nhất\" không lặp lại được (D đơn lẻ đã đủ)"
         if masud("hybrid V3 T=60 [D]") <= masud("hybrid V3 T=60") + 0.01 else "Mở rộng: vòng kín detector → MTD"],
        ["McMahan 2017 (FedAvg)", "Trung bình trọng số theo số mẫu", "FedAvg 9 client, scaler/ngưỡng cục bộ",
         "Áp dụng"],
        ["Yin 2018 (median, trimmed-mean)", "Gộp bền vững Byzantine theo từng tọa độ",
         "So với FedAvg dưới đầu độc dữ liệu và khuếch đại cập nhật", "Áp dụng"],
    ], columns=["Bài báo", "Nội dung bài báo", "DT043-CK", "Quan hệ"]), "Ánh xạ nội dung cuối kỳ với các bài báo",
        font=8, col_widths_cm=[2.8, 4.6, 5.8, 2.8])
    R.h2("7.3 Giới hạn và mối đe dọa với tính hợp lệ")
    R.bullets([
        "**Không có phần cứng edge thật (Raspberry Pi):** không mượn được thiết bị nên vẫn dùng profile edge giả lập (1 "
        "luồng, ghim 1 E-core của i7-13650HX); năng lượng là proxy theo CPU-time × công suất lõi giả định. Latency trên ARM "
        "Cortex-A sẽ cao hơn nhiều lần; kết luận \"đủ nhanh\" dựa trên biên an toàn lớn (hàng chục nghìn mẫu/s), chưa được "
        "đo trực tiếp. Pipeline trích đặc trưng AfterImage (phần tốn nhất trên gateway thật) không được đo.",
        "**NR dựa vào ngữ nghĩa một đặc trưng:** kẻ tấn công không giả mạo nguồn (hoặc dùng một tập nguồn nhỏ lặp lại), "
        "hoặc flood chậm dưới k*/n, sẽ không bị NR bắt; khi đó flood trở lại vùng của AE. Đây là đánh đổi có chủ đích: NR "
        "buộc kẻ tấn công từ bỏ giả mạo nguồn – thứ làm flood khó truy vết.",
        "**k* và trôi phân phối benign:** chọn k* để FPR = 0 trên DSopt không bảo đảm FPR thấp trên đoạn benign sau; một số "
        "thiết bị có FPR của NR vượt mục tiêu (mục 3.7).",
        "**Mạng giả lập:** các hằng số thời gian (λ, downtime, cooldown, 100 gói/bước) là giả định; kẻ tấn công là mô hình "
        "xác suất trên đồ thị THARM, không phải mã độc thật; lưu lượng bot là đoạn phát lại của N-BaIoT (không phải lưu "
        "lượng của chính cuộc tấn công trong mô phỏng). Chỉ dùng điểm của seed 42.",
        "**FL:** mô phỏng tuần tự trong một tiến trình; không có mã hóa, không có differential privacy, không đo băng thông "
        "thật; chỉ 1 client độc hại với 2 kiểu tấn công đơn giản; n = 5 seed.",
        "**Thống kê:** Wilcoxon trên 9 thiết bị có p nhỏ nhất 0,002; nhiều so sánh trong CK1 đã hiệu chỉnh Holm nhưng các "
        "phân tích CK2/CK3 mang tính mô tả (KTC 95%).",
    ])
    R.h2("7.4 An toàn và đạo đức")
    R.para("Chỉ dùng dữ liệu công khai N-BaIoT (CC BY 4.0) trên máy cá nhân. Không chạy mã độc, không quét hay tấn công hệ "
           "thống thật. \"Kẻ tấn công\" của CK2 và \"client độc hại\" của CK3 chỉ là mô phỏng trong bộ nhớ; hành động MTD của "
           "backend chỉ được ghi vào CSDL. Không commit dữ liệu thô.")
    R.h2("7.5 Kết luận và hướng phát triển")
    R.para("KẾT_LUẬN")   # được thay bằng văn bản cuối cùng trong build_report_ck.py
    R.h2("7.6 Tài liệu tham khảo")
    R.numbered([
        "M. T. Masud, M. Keshk, N. Moustafa, B. Turnbull, W. Susilo, \"Vulnerability defence using hybrid moving target "
        "defence in Internet of Things systems,\" Computers & Security, vol. 153, 104380, 2025. doi:10.1016/j.cose.2025.104380.",
        "Y. Meidan, M. Bohadana, Y. Mathov, Y. Mirsky, D. Breitenbacher, A. Shabtai, Y. Elovici, \"N-BaIoT – Network-based "
        "detection of IoT botnet attacks using deep autoencoders,\" IEEE Pervasive Computing, 17(3), 2018. arXiv:1805.03409.",
        "Y. Meidan et al., \"detection_of_IoT_botnet_attacks_N_BaIoT,\" UCI Machine Learning Repository, 2018. "
        "doi:10.24432/C5RC8J. CC BY 4.0.",
        "Y. Mirsky, T. Doitshman, Y. Elovici, A. Shabtai, \"Kitsune: An ensemble of autoencoders for online network intrusion "
        "detection,\" NDSS, 2018.",
        "H. B. McMahan, E. Moore, D. Ramage, S. Hampson, B. Agüera y Arcas, \"Communication-efficient learning of deep networks from "
        "decentralized data,\" AISTATS, 2017.",
        "D. Yin, Y. Chen, K. Ramchandran, P. Bartlett, \"Byzantine-robust distributed learning: Towards optimal statistical "
        "rates,\" ICML, 2018.",
        "E. Bagdasaryan, A. Veit, Y. Hua, D. Estrin, V. Shmatikov, \"How to backdoor federated learning,\" AISTATS, 2020.",
        "J. B. Hong, D. S. Kim, \"Assessing the effectiveness of moving target defenses using security models,\" IEEE "
        "Transactions on Dependable and Secure Computing, 13(2), 2016.",
        "TensorFlow Lite – Post-training quantization, tài liệu chính thức TensorFlow.",
    ])


def appendix(R: Report, root):
    R.h1("Phụ lục")
    R.h2("A. Hướng dẫn tái lập (tại thư mục DT043-CK/src)")
    R.code("""
py -3.11 -m venv .venv
.venv\\Scripts\\python -m pip install -r requirements.txt
$env:PYTHONIOENCODING = "utf-8"
powershell -ExecutionPolicy Bypass -File run_all.ps1        # giữa kỳ (bỏ qua nếu đã có) + CK1, CK2, CK3, tiêu chí
# hoặc từng bước cuối kỳ:
.venv\\Scripts\\python ai/scripts/13_ck1_flood.py --workers 3      # CK1: 9 thiết bị x 5 seed
.venv\\Scripts\\python ai/scripts/14_ck1_aggregate.py
.venv\\Scripts\\python ai/scripts/15_ck1_bench.py                  # máy rảnh
.venv\\Scripts\\python ai/scripts/08_export_deploy.py              # gói V3
.venv\\Scripts\\python ai/scripts/16_ck2_mtd_emulation.py          # CK2: 300 lần chạy/cấu hình
.venv\\Scripts\\python ai/scripts/17_ck3_fl.py --workers 2          # CK3: 45 lần chạy FL
.venv\\Scripts\\python ai/scripts/18_ck3_aggregate.py
.venv\\Scripts\\python ai/scripts/19_ck_criteria.py
.venv\\Scripts\\python -m uvicorn backend.app.main:app --port 8000
# mở http://127.0.0.1:8000/?emu=hybrid_V3:evasive
""")
    R.h2("B. Cấu trúc kết quả cuối kỳ")
    R.code("""
results/raw/CK1/<thiết bị>/seed=<s>/metrics.json   13 cấu hình + ablation n + độ trễ luồng
results/raw/CK1_edge/bench.csv                      edge benchmark V1 / V1+NR / V3 đầy đủ / V4
results/raw/CK3/<gộp>_<tấn công>/seed=<s>.json      FL: lịch sử vòng, kết quả từng client
results/tables/ck1_*.csv, ck2_*.csv, ck3_*.csv, ck_criteria_check.csv
results/figures/fig_ck1_*.png, fig_ck2_*.png, fig_ck3_*.png
results/ck2_trace_example.json                      vết thời gian minh họa (lai V1 vs V3)
artifacts/models/CK1/<thiết bị>/                    v1_int8.tflite, v3_meta.json, v4_ensemble_int8.tflite (seed 42)
artifacts/emulation/<thiết bị>.npz                  cờ detector đã nén bit cho backend/dashboard
artifacts/deploy/<thiết bị>/                        gói V3: model.tflite, scaler.json, meta.json (+ nr)
""")
    R.h2("C. Mã nguồn mới so với giữa kỳ")
    R.table(pd.DataFrame([
        ["ai/src/nbaiot/novelty.py", "Cờ nguồn mới, đếm cửa sổ, chọn k*, căn lưới V3, đánh giá"],
        ["ai/src/nbaiot/kitnet.py", "Nhóm đặc trưng, ensemble AE, tầng đầu ra, KitNET-lite"],
        ["ai/src/nbaiot/ck_flood.py", "Một lần chạy CK1 (13 cấu hình, int8, ablation, độ trễ)"],
        ["ai/src/nbaiot/mtd/emulation.py", "Mạng giả lập THARM + phát lại + detector luồng + MTD + kẻ tấn công"],
        ["ai/src/nbaiot/fl.py", "Gộp FedAvg/median/trimmed, đầu độc, vòng FL"],
        ["ai/scripts/13–19_*.py", "Chạy, tổng hợp, benchmark, mô phỏng, FL, đối chiếu tiêu chí"],
        ["backend/app/{detector,main,schemas,mtd,settings}.py", "NR trong backend, API mô phỏng, bảng CK"],
        ["frontend/{index.html,app.js,style.css}", "Biểu đồ AE/NR, khung mạng giả lập, chọn bảng thí nghiệm"],
        ["ai/tests/test_ck.py, backend/tests/test_api_ck.py", "Kiểm thử phần cuối kỳ"],
    ], columns=["File", "Nội dung"]), "File mới / sửa trong bài cuối kỳ", font=9, col_widths_cm=[6.5, 9.5])
