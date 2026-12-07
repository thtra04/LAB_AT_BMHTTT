"""Báo cáo cuối kỳ – bìa, Chương 1 (mở đầu), Chương 2 (tóm tắt nền tảng giữa kỳ)."""
from __future__ import annotations

import pandas as pd

from chapters_results import Results
from docx_helpers import Report


def cover(R: Report):
    R.para("Họ và tên: Hoàng Thanh Trà", justify=False)
    R.para("MSSV: 1150080120", justify=False)
    R.para("Lớp: 11_ĐHCNPM_2", justify=False)
    R.para("Học phần: An toàn Bảo mật Hệ thống thông tin – Bài cuối kỳ", justify=False)
    R.para("Link GitHub: https://github.com/thtra04/LAB_AT_BMHTTT (thư mục DT043-CK)", justify=False)
    R.para("")
    R.para("ĐỀ TÀI DT043 – BÁO CÁO CUỐI KỲ", bold=True, size=15, align="center")
    R.para("PHÁT HIỆN BOTNET IoT TẠI EDGE VÀ MOVING TARGET DEFENCE LAI VÒNG KÍN", bold=True, size=18,
           align="center")
    R.para("Nâng cấp từ bài giữa kỳ: bắt flood giả mạo nguồn bằng bộ đếm độ mới nguồn, MTD lai kích hoạt bởi bộ phát "
           "hiện thật trên mạng giả lập theo topology của bài báo chính, và học liên kết chống đầu độc",
           italic=True, align="center")
    R.para("")
    R.para("Dữ liệu: N-BaIoT (UCI, CC BY 4.0) · Paper chính: Masud et al., Computers & Security 153 (2025) 104380 · "
           "Paper tham chiếu kỹ thuật: Meidan et al., IEEE Pervasive Computing (2018)", size=11, align="center")
    R.para("Tháng 12/2026", align="center")
    R.page_break()
    R.para("MỤC LỤC", bold=True, size=14, align="center")
    R.toc()
    R.page_break()


def ch1_intro(R: Report, G: Results):
    b0 = G.summ.loc["E1_baseline"]
    q = G.quant[(G.quant.exp == "E4_light") & (G.quant["mode"] == "int8") & (G.quant.calib == "recal")].iloc[0]
    R.h1("Chương 1. Mở đầu")
    R.h2("1.1 Từ bài giữa kỳ đến bài cuối kỳ")
    R.para("Bài giữa kỳ xây dựng bộ phát hiện bất thường bằng autoencoder (AE) huấn luyện riêng cho từng thiết bị IoT trên "
           "N-BaIoT, thu nhỏ model, lượng tử hóa int8 và đo chi phí trên profile edge giả lập; đồng thời tái lập có chọn "
           "lọc mô hình 3-layer THARM của bài báo chính về Moving Target Defence (MTD). Trên 6 tiêu chí chốt trước, chỉ "
           "tiêu chí edge (RQ5) đạt; bài giữa kỳ báo cáo nguyên trạng và chỉ ra nguyên nhân chính.")
    R.table(pd.DataFrame([
        ["B0 – AE Meidan per-device", f"{b0.macro_f1_mean:.3f}", f"{b0.tpr_mean:.3f}", f"{b0.fpr_mean:.4f}"],
        ["B1 – model chung + chuẩn hóa/ngưỡng riêng", f"{G.summ.loc['E2_shared_pdnorm', 'macro_f1_mean']:.3f}",
         f"{G.summ.loc['E2_shared_pdnorm', 'tpr_mean']:.3f}", f"{G.summ.loc['E2_shared_pdnorm', 'fpr_mean']:.4f}"],
        ["B2 – Isolation Forest", f"{G.summ.loc['E3_iforest', 'macro_f1_mean']:.3f}",
         f"{G.summ.loc['E3_iforest', 'tpr_mean']:.3f}", f"{G.summ.loc['E3_iforest', 'fpr_mean']:.4f}"],
        ["V1 int8 + hiệu chỉnh ngưỡng (8.059 tham số, 15,3 KB)", f"{q.macro_f1_mean:.3f}", f"{q.tpr_mean:.3f}",
         f"{q.fpr_mean:.4f}"],
    ], columns=["Cấu hình giữa kỳ", "macro-F1", "TPR", "FPR"]), "Kết quả chính của bài giữa kỳ (9 thiết bị × 5 seed)",
        col_widths_cm=[8.6, 2.4, 2.4, 2.4])
    R.para("Ba lỗ hổng được nêu ở cuối bài giữa kỳ là điểm xuất phát của bài cuối kỳ:")
    R.numbered([
        "**Bỏ sót flood BASHLITE tcp/udp.** 8/10 loại tấn công có recall ≈ 1, nhưng gafgyt/tcp và gafgyt/udp chỉ đạt "
        "0,42–0,47, kéo TPR toàn cục xuống 0,82. Bài giữa kỳ chỉ khoanh vùng nguyên nhân (ngưỡng + đặc tính flood), "
        "chưa có cách sửa.",
        "**MTD chưa có vòng kín.** Mô phỏng MTD giữa kỳ dùng xác suất trừu tượng; bộ kích hoạt AE chỉ được biểu diễn bằng "
        "tỉ lệ phát hiện tổng hợp, không có lưu lượng, không có trạng thái cửa sổ, không có kẻ tấn công di chuyển theo "
        "topology của bài báo chính.",
        "**Huấn luyện tập trung.** Mọi cấu hình giữa kỳ cần gom lưu lượng của các thiết bị về một nơi, trái với lý do "
        "chọn edge (riêng tư, băng thông) và mở ra rủi ro đầu độc khi một gateway bị chiếm.",
    ])
    R.h2("1.2 Mục tiêu cuối kỳ")
    R.bullets([
        "**CK1 – Bắt flood giả mạo nguồn:** tìm nguyên nhân gốc bằng dữ liệu, thêm một bộ đếm độ mới nguồn (NR) theo tốc "
        "độ gần như không tốn tài nguyên, ghép với V1 int8 thành **V3**; thử thêm một ensemble AE nhỏ kiểu Kitsune (**V4**).",
        "**CK2 – MTD lai vòng kín trên mạng giả lập:** dựng mạng 8 VM đúng topology THARM của bài báo chính, mỗi VM phát "
        "lại lưu lượng N-BaIoT thật, bộ phát hiện thật (V1 hoặc V3) kích hoạt MTD, kẻ tấn công di chuyển theo đồ thị.",
        "**CK3 – Học liên kết (FL):** 9 gateway cùng huấn luyện một AE mà không chia sẻ dữ liệu; so sánh FedAvg với gộp "
        "chống đầu độc khi có một client độc hại.",
        "Nâng cấp hệ thống demo 4 tầng (gói V3, API mô phỏng MTD, dashboard) và bộ tài liệu (báo cáo, slide, notebook, "
        "video mẫu, README tái lập).",
    ])
    R.para("**Ngoài phạm vi:** chạy trên Raspberry Pi thật (không có phần cứng – xem mục hạn chế), thêm dataset mới, "
           "bắt gói tin thật, chạy mã độc hay tác động lên mạng thật.")
    R.h2("1.3 Câu hỏi nghiên cứu và tiêu chí thành công (chốt trước)")
    R.para("Tiêu chí cuối kỳ được chốt ngày 07/12/2026 **trước khi** chạy CK1, CK2, CK3 (file "
           "tailieu/docs/tieu_chi_thanh_cong_CK.md). Trước khi chốt chỉ xem thống kê mô tả về tỉ lệ gói \"nguồn mới\" "
           "của 3 thiết bị; chưa chạy bộ phát hiện mới nào trên tập test. Tiêu chí không đạt được báo cáo nguyên trạng.")
    R.table(pd.DataFrame([
        ["CK-RQ1", "NR + V1 int8 (V3) có bắt được flood tcp/udp?",
         "Recall gafgyt/tcp và udp ≥ 0,95 ở ≥ 8/9 thiết bị; FPR TB ≤ 0,005"],
        ["CK-RQ2", "V3 tốt hơn V1, bằng/hơn Isolation Forest?", "macro-F1 V3 > V1 (Wilcoxon một phía p < 0,05) và ≥ 0,886"],
        ["CK-RQ3", "Chi phí thêm của NR ở edge", "p95 tăng ≤ 1 µs/mẫu; trạng thái ≤ 1 KB; gói V3 ≤ 50 KB"],
        ["CK-RQ4", "Ensemble AE nhóm đặc trưng (V4) thay được V1? (thăm dò)", "Tham số ≤ 8.059 và macro-F1 V4 > V1 (p < 0,05)"],
        ["CK-RQ5", "MTD lai kích hoạt bởi cảnh báo trên mạng giả lập",
         "Cùng số lần MTD: lai V3 giảm tỉ lệ chiếm mục tiêu ≥ 20% so với time-based và giảm thời gian lộ diện so với lai V1"],
        ["CK-RQ6", "FL thay cho huấn luyện tập trung",
         "(a) FedAvg trong ±0,03 macro-F1 so với tập trung; (b) có 1 client độc hại: gộp bền vững |Δ| ≤ 0,03, FedAvg giảm > 0,05"],
    ], columns=["Mã", "Câu hỏi", "Tiêu chí (chốt trước)"]), "Câu hỏi nghiên cứu và tiêu chí cuối kỳ",
        col_widths_cm=[1.6, 6.4, 8.0], font=9)
    R.para("Ở những chỗ văn bản tiêu chí chưa nói rõ, cách đọc **chặt hơn** được chốt trong mã đối chiếu "
           "(ai/scripts/18_ck3_aggregate.py, 19_ck_criteria.py) trước khi chạy CK2 và CK3: CK-RQ5 phải đạt ở cả 2 loại kẻ "
           "tấn công × 2 chu kỳ lai (4 cấu hình); CK-RQ6(b) phải đạt ở cả 2 kịch bản đầu độc; \"gói V3\" tính cả model, "
           "scaler và meta của thiết bị lớn nhất.")
    R.h2("1.4 Đóng góp mới so với giữa kỳ")
    R.bullets([
        "Chỉ ra nguyên nhân gốc của lỗi tcp/udp bằng dữ liệu: ~99,9% gói flood có H_L0.01_weight ≈ 1 (IP nguồn chưa từng "
        "thấy – dấu hiệu giả mạo), trong khi benign test chỉ 0–2,7%; một gói như vậy là hợp lệ nhưng một chuỗi dài thì không.",
        "Bộ đếm độ mới nguồn (NR): 1 so sánh + 1 bộ đệm vòng 100 byte mỗi thiết bị, tham số chọn chỉ trên benign; "
        "ghép với V1 int8 thành V3; đánh giá công bằng trên cùng lưới vị trí với mọi baseline.",
        "Ensemble AE nhỏ theo nhóm đặc trưng (KitNET-lite, ~2 nghìn tham số) lượng tử hóa int8 – phép thử xem thay đổi "
        "kiến trúc có tự giải quyết được tcp/udp hay không.",
        "Mô phỏng MTD lai **vòng kín** đầu tiên của đề tài: topology và ASP của bài báo chính + lưu lượng thật + bộ phát hiện "
        "thật + kẻ tấn công di chuyển; so sánh chính sách ở cùng ngân sách số lần MTD.",
        "Học liên kết 9 client với chuẩn hóa/ngưỡng cục bộ, so sánh FedAvg – median – trimmed-mean dưới hai kiểu đầu độc.",
        "Hệ thống demo nâng cấp: gói V3 có kiểm tra toàn vẹn, API và giao diện mô phỏng MTD vòng kín, bảng thí nghiệm CK.",
        "Hai phát hiện về phương pháp: (1) phép shuffle tổng quát hóa từ ví dụ của bài báo suy biến khi áp dụng lặp lại "
        "(cắt vĩnh viễn đường tới mục tiêu → ASR = 0 giả tạo) – thay bằng shuffle hoán đổi vị trí giữ đồ thị đẳng cấu; "
        "(2) trong học liên kết, macro-F1 phía client có thể che giấu một model đã bị phá hủy – máy chủ cần giám sát val loss.",
    ])
    R.h2("1.5 Bố cục báo cáo")
    R.para("Chương 2 tóm tắt nền tảng giữa kỳ dùng lại. Chương 3, 4, 5 lần lượt trình bày CK1, CK2, CK3 (phương pháp, "
           "thiết lập, kết quả, thảo luận). Chương 6 mô tả hệ thống demo nâng cấp. Chương 7 đối chiếu tiêu chí, ánh xạ với "
           "các bài báo, nêu giới hạn và kết luận. Phụ lục hướng dẫn tái lập.")


def ch2_recap(R: Report, G: Results, root):
    R.h1("Chương 2. Nền tảng từ bài giữa kỳ")
    R.para("Chương này chỉ tóm tắt các thành phần được dùng lại; chi tiết nằm trong báo cáo giữa kỳ "
           "(tailieu/giua_ky/BaoCao_DT043_1150080120_HoangThanhTra.docx).")
    R.h2("2.1 Hai bài báo nền")
    R.bullets([
        "**Paper chính – Masud et al. (2025):** đánh giá việc kết hợp các kỹ thuật MTD (shuffle, diversity, redundancy) "
        "bằng mô hình đồ thị tấn công 3-layer THARM trên 8 VM, 32 CVE; kết luận shuffle + diversity cho rủi ro thấp nhất. "
        "Hạn chế: chỉ mô phỏng, chỉ MTD theo thời gian, **không có bộ phát hiện** kích hoạt MTD. Giữa kỳ đã tái lập rủi ro "
        "mức VM (±0,01), đường tấn công (−0,8%) và 6/7 kết luận định tính (E11, E12).",
        "**Paper tham chiếu kỹ thuật – Meidan et al. (2018), N-BaIoT:** AE sâu per-device trên 115 đặc trưng AfterImage "
        "(Kitsune), ngưỡng tr* = mean + std trên DSopt, cửa sổ biểu quyết ws* nhỏ nhất cho FPR = 0 trên DSopt.",
    ])
    R.h2("2.2 Dữ liệu và chống rò rỉ")
    R.para("N-BaIoT gồm 7,06 triệu dòng, 115 đặc trưng thống kê luồng trên 5 cửa sổ thời gian (λ = 5, 3, 1, 0,1, 0,01), "
           "9 thiết bị, 2 botnet (Mirai 5 loại, BASHLITE 5 loại). Benign của mỗi thiết bị chia theo thời gian thành DStrn / "
           "DSopt / DStst với vùng đệm 500 dòng, loại dòng test trùng train/opt; scaler z-score fit riêng từng thiết bị chỉ "
           "trên DStrn. Bài cuối kỳ giữ nguyên toàn bộ quy trình này (cùng mã nguồn, cùng 5 seed 42, 1337, 2024, 7, 123).")
    R.h2("2.3 Các model và quy tắc quyết định dùng lại")
    R.table(pd.DataFrame([
        ["B0", "AE Meidan 115-86-58-38-29-…-115", "36.876", "baseline tái lập"],
        ["V1", "AE nhẹ 115-32-8-32-115", "8.059", "biến thể giữa kỳ; bản int8 full-integer 15,3 KB + hiệu chỉnh ngưỡng"],
        ["B2 (IF)", "Isolation Forest 100 cây", "–", "baseline không phải mạng nơ-ron"],
        ["B1", "AE Meidan chung 9 thiết bị, chuẩn hóa + ngưỡng riêng", "36.876", "mốc so sánh cho FL (CK3)"],
    ], columns=["Mã", "Kiến trúc", "Tham số", "Vai trò cuối kỳ"]), "Các model giữa kỳ được dùng lại",
        col_widths_cm=[1.8, 6.2, 2.0, 6.0], font=10)
    R.para("Quy tắc quyết định: điểm bất thường s_t (MSE tái tạo với AE, −score với IF) > tr* tạo cờ; cửa sổ ws* cảnh báo "
           "khi đa số cờ trong ws* mẫu liên tiếp là 1. Đánh giá mức cửa sổ: TPR, FPR, macro-F1 (trung bình F1 của lớp "
           "benign và lớp tấn công), F1 cân bằng, MCC, recall theo loại tấn công.")
    R.h2("2.4 Hệ thống demo 4 tầng")
    R.para("AI (thư viện nbaiot + script) xuất gói triển khai cho từng thiết bị (model.tflite, scaler.json, meta.json có "
           "SHA-256); Backend FastAPI nạp gói, từ chối gói bị sửa, cung cấp API phát hiện/phát lại/cảnh báo/MTD; "
           "Database SQLite lưu cảnh báo và hành động MTD; Frontend là dashboard HTML/JS thuần. Bài cuối kỳ mở rộng cả 4 "
           "tầng (Chương 6).")
    R.figure(root / "results" / "figures" / "fig_recall_per_attack.png",
             "Giữa kỳ: recall theo loại tấn công – lỗ hổng gafgyt tcp/udp (đầu vào của CK1)", width_cm=15)
