# Tiêu chí thành công – phần nâng cấp cuối kỳ (DT043-CK)

Ngày chốt: 07/12/2026, **trước khi chạy** ma trận thí nghiệm CK1, mô phỏng CK2 và thí nghiệm FL CK3.
Đã xem trước khi chốt: thống kê mô tả (EDA) của 3 thiết bị (Danmini, Ennio, SimpleHome 1003) về tỉ lệ gói "nguồn mới" trong benign và trong từng loại tấn công. Chưa chạy bất kỳ bộ phát hiện mới nào trên tập test.
Không chỉnh tiêu chí sau khi có kết quả; tiêu chí không đạt được báo cáo nguyên trạng như bài giữa kỳ.

## Bối cảnh (kết luận của bài giữa kỳ)

- Toàn bộ suy giảm của AE đến từ BASHLITE (gafgyt) **tcp/udp**: recall 0.42–0.47, trong khi 8/10 loại tấn công còn lại có recall ≈ 1.0.
- EDA cuối kỳ: ~99,9% gói tcp/udp có `H_L0.01_weight` ≈ 1 (luồng của IP nguồn **chưa từng thấy** trong ~100 s gần nhất – dấu hiệu giả mạo IP nguồn), cả đoạn ~90.000 dòng chỉ có ~100 vector khác nhau. Trong benign tỉ lệ này 0,02–0,11%. Một gói "nguồn mới" đơn lẻ là hợp lệ, nhưng **một chuỗi dài** gói nguồn mới thì không → cần tín hiệu theo **tốc độ** (rate), không phải theo từng gói.

## Câu hỏi nghiên cứu và tiêu chí

| Mã | Câu hỏi | Tiêu chí đạt (chốt trước) |
|---|---|---|
| CK-RQ1 | Bộ đếm độ mới nguồn (NR) ghép với V1 int8 (gọi là **V3**) có bắt được flood tcp/udp giả mạo nguồn không? | Recall cửa sổ của gafgyt/tcp **và** gafgyt/udp ≥ 0.95 ở ≥ 8/9 thiết bị (trung bình 5 seed), FPR cửa sổ trung bình trên benign test ≤ 0.005 |
| CK-RQ2 | V3 có tốt hơn V1 và bằng/hơn Isolation Forest không? | macro-F1 V3 > V1 (Wilcoxon một phía trên 9 thiết bị, p < 0.05) **và** macro-F1 trung bình V3 ≥ 0.886 (B2 IF giữa kỳ) |
| CK-RQ3 | Chi phí thêm của NR ở edge | p95 tăng ≤ 1 µs/mẫu, trạng thái thêm ≤ 1 KB, gói model V3 int8 ≤ 50 KB |
| CK-RQ4 | Ensemble AE nhỏ theo nhóm đặc trưng (**V4, KitNET-lite**, không dùng NR) có thay được V1 không? (thăm dò) | Tham số V4 ≤ tham số V1 (8,059) **và** macro-F1 V4 > V1 (Wilcoxon một phía, p < 0.05) |
| CK-RQ5 | MTD lai kích hoạt bởi cảnh báo trên mạng giả lập (topology bài báo chính) | Ở cùng ngân sách số lần MTD, MTD lai kích hoạt bởi V3 giảm **tỉ lệ kẻ tấn công chiếm được mục tiêu** ≥ 20% (tương đối) so với MTD time-based, **và** giảm thời gian lộ diện trung bình so với MTD lai kích hoạt bởi V1 |
| CK-RQ6 | Học liên kết (FL) thay cho gom dữ liệu tập trung | (a) FedAvg (9 client, chuẩn hóa + ngưỡng riêng tại client) có macro-F1 trong khoảng ±0.03 so với model chung huấn luyện tập trung cùng kiến trúc; (b) khi có 1 client độc hại, gộp chống đầu độc (median hoặc trimmed-mean) giữ |Δmacro-F1| ≤ 0.03 so với không bị tấn công, trong khi FedAvg giảm > 0.05 |

## Quy ước đánh giá (giữ như giữa kỳ, thêm cho phần mới)

- Chia theo thời gian, purge gap 500, xóa dòng test trùng train/opt; scaler, ngưỡng, `ws*` và mọi tham số của NR **chỉ** chọn trên benign DStrn/DSopt. Không dùng dữ liệu tấn công để chọn bất kỳ tham số nào.
- NR: cờ "nguồn mới" `f_t = 1[H_L0.01_weight < 1.5]`; cửa sổ n = 100 gói (chốt trước, có ablation n ∈ {20, 50, 100, 200, 500} chỉ để báo cáo độ nhạy); ngưỡng đếm `k*` = số cờ lớn nhất trong một cửa sổ trên DSopt + 1 (FPR = 0 trên DSopt, cùng nguyên tắc với `ws*`), giới hạn `k* ≤ n/2`.
- V3 cảnh báo tại vị trí t nếu **AE (vote ws*) hoặc NR** cảnh báo; chỉ đánh giá các vị trí có đủ cả hai cửa sổ; V1/B0/IF được đánh giá lại trên **cùng lưới vị trí** để so sánh công bằng.
- 5 seed `[42, 1337, 2024, 7, 123]`, 9 thiết bị; báo cáo mean ± std, KTC 95%; Wilcoxon theo thiết bị (trung bình theo seed), hiệu chỉnh Holm cho nhóm so sánh CK1.
- Không chỉ báo cáo Accuracy: macro-F1, TPR, FPR, F1 cân bằng, MCC, recall theo loại tấn công, độ trễ phát hiện.
