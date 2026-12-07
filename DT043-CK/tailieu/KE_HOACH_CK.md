# KẾ HOẠCH NÂNG CẤP CUỐI KỲ – DT043-CK

| Mục | Nội dung |
|---|---|
| Sinh viên | Hoàng Thanh Trà – MSSV 1150080120 – Lớp 11_ĐHCNPM_2 |
| Ngày lập | 07/12/2026 |
| Nền tảng | Bài giữa kỳ DT043 (thư mục `../DT043`, báo cáo giữa kỳ lưu nguyên trong `giua_ky/`) |
| Thư mục làm bài | `DT043-CK/` – mã nguồn `src/`, tài liệu `tailieu/`; dữ liệu và `.venv` dùng chung với `DT043/src` qua junction (không sao chép 6 GB) |
| Tiêu chí thành công | [docs/tieu_chi_thanh_cong_CK.md](docs/tieu_chi_thanh_cong_CK.md) – **chốt trước khi chạy**, không chỉnh theo kết quả |

---

## 1. Xuất phát điểm: ba lỗ hổng của bài giữa kỳ

| # | Lỗ hổng (đã nêu trong báo cáo giữa kỳ) | Hướng nâng cấp cuối kỳ |
|---|---|---|
| 1 | AE bỏ sót flood **BASHLITE tcp/udp** (recall 0.42–0.47) → TPR 0.82, RQ1–RQ4 không đạt | **CK1** – tìm nguyên nhân gốc bằng EDA (giả mạo IP nguồn → gói nào cũng "nguồn mới") và thêm **bộ đếm độ mới nguồn (NR)** theo tốc độ; thử thêm ensemble AE nhỏ kiểu Kitsune (V4) |
| 2 | MTD chỉ mô phỏng bằng xác suất, bộ kích hoạt AE dùng cờ tổng hợp, không có vòng kín | **CK2** – mạng giả lập theo đúng topology THARM của bài báo chính; 7 VM phát lại lưu lượng N-BaIoT thật, bộ phát hiện thật (V1, V3) kích hoạt MTD; kẻ tấn công di chuyển theo đồ thị; đo tỉ lệ chiếm mục tiêu, thời gian lộ diện, chi phí |
| 3 | Huấn luyện tập trung: phải gom dữ liệu mạng của mọi thiết bị về một chỗ | **CK3** – học liên kết (FL) 9 client, FedAvg so với gộp chống đầu độc (median, trimmed-mean), có 1 client độc hại |

Hướng **không** làm: chạy trên Raspberry Pi thật (không có phần cứng) → ghi vào mục hạn chế, giữ profile edge giả lập 1 E-core như giữa kỳ. Không thêm dataset mới.

## 2. Phương pháp tóm tắt

- **CK1:** cờ `f_t = 1[H_L0.01_weight < 1.5]`; NR cảnh báo khi số cờ trong n = 100 gói gần nhất ≥ k*, k* = max trên DSopt + 1 (FPR = 0 trên DSopt, cùng nguyên tắc `ws*`). V3 = V1 int8 **hoặc** NR, đánh giá trên cùng lưới vị trí với V1/B0/IF. Ablation n ∈ {20, 50, 100, 200, 500}. V4 KitNET-lite: phân cụm tương quan → nhóm ≤ 10 đặc trưng → AE nhỏ mỗi nhóm + AE đầu ra; int8. Edge benchmark đo chi phí thêm của NR mỗi gói.
- **CK2:** Monte Carlo 300 lần/cấu hình; chính sách: không MTD, time-based (10 chu kỳ, vẽ đường chi phí – an ninh), time-based nhắm máy trung tâm, event (V1/V3), lai (V1/V3 × T = 20, 60), lai V3 chỉ S hoặc chỉ D; 2 loại kẻ tấn công (hỗn hợp 10 loại, né tránh chỉ tcp/udp). So sánh ở **cùng số lần MTD** bằng nội suy theo log(move).
- **CK3:** 40 vòng, 1 epoch cục bộ, dừng sớm theo val loss trung bình của client trung thực (patience 6); scaler + ngưỡng riêng tại client; 3 cách gộp × 3 kịch bản (không tấn công, đầu độc dữ liệu, khuếch đại ×9 + khai man số mẫu) × 5 seed.

## 3. Lịch thực hiện

| Ngày | Việc | Đầu ra |
|---|---|---|
| 07/12 | Dựng thư mục, EDA nguyên nhân tcp/udp, chốt tiêu chí CK | `tieu_chi_thanh_cong_CK.md` |
| 07/12 | Viết `novelty.py`, `kitnet.py`, `ck_flood.py`, test; chạy ma trận CK1 (9 thiết bị × 5 seed) | `results/raw/CK1/` |
| 07–08/12 | `emulation.py` + CK2; `fl.py` + CK3; backend/dashboard V3 + mô phỏng | bảng/hình `ck2_*`, `ck3_*`, API `/api/emulation` |
| 08/12 | Tổng hợp, kiểm định, đối chiếu tiêu chí | `ck_criteria_check.csv` |
| 08–09/12 | Báo cáo Word cuối kỳ, slide, kịch bản, notebook, video mẫu, README | `tailieu/bao_cao`, `tailieu/thuyet_trinh`, `tailieu/video` |
| trước hạn nộp | **Sinh viên** quay video demo thật, đọc lại báo cáo, commit + push | – |

## 4. Rủi ro và cách xử lý

| Rủi ro | Xử lý |
|---|---|
| NR gây báo động giả khi benign có đợt nhiều nguồn mới | k* chọn trên DSopt; báo cáo FPR trung thực; ablation n |
| Thiếu RAM khi chạy song song (TF + dữ liệu 9 thiết bị) | `--workers 3`, CK2/CK3 chạy sau CK1; script bỏ qua lần chạy đã xong |
| XNNPACK không dựng được ensemble int8 | fallback sang op resolver builtin (đã xử lý trong `TFLiteRunner`) |
| Mô phỏng MTD bị hiểu như tấn công thật | chỉ là mô phỏng rời rạc trong bộ nhớ, không có gói tin thật, không quét mạng |

## 5. An toàn và đạo đức

Chỉ dùng N-BaIoT công khai (CC BY 4.0). Không chạy mã độc, không quét/tấn công hệ thống thật; "kẻ tấn công" trong CK2 và "client độc hại" trong CK3 chỉ là mô phỏng trong bộ nhớ trên máy cá nhân.
