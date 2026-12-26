# Quy trình vòng 2 – cải tiến sau khi đã có kết quả vòng 1 (DT043-CK)

Viết ngày 26/12/2026, **trước** khi chạy các ma trận chính thức của vòng 2 (CK1r2, CK2r2, CK3r2).

## 1. Vị trí của vòng 2

- Kết quả theo tiêu chí chốt trước (vòng 1, 07/12/2026) là **3/7** và giữ nguyên. Vòng 2 không thay thế kết quả đó.
- Vòng 2 thiết kế lại **sau khi đã thấy** kết quả vòng 1 trên cùng tập test. Vì vậy kết quả vòng 2 cho biết "hệ thống sau cải tiến đạt đến đâu", **không phải** một lần kiểm chứng độc lập. Muốn kiểm chứng độc lập cần dữ liệu mới.
- Bảy ngưỡng tiêu chí trong [tieu_chi_thanh_cong_CK.md](tieu_chi_thanh_cong_CK.md) và cách đọc chặt trong `18_ck3_aggregate.py`, `19_ck_criteria.py` **không đổi**.
- Mỗi ma trận chạy một lần trên 5 seed chính thức. Mục nào không đạt thì ghi không đạt. Sau khi chạy chỉ được sửa lỗi lập trình, và phải ghi vào nhật ký.

## 2. Thay đổi và căn cứ

| Phần | Nguyên nhân ở vòng 1 | Thay đổi ở vòng 2 | Căn cứ chọn |
|---|---|---|---|
| NR (CK-RQ1, 2, 5) | k* = (cực đại trên DSopt) + 1 = 2–7: cực đại của mẫu hữu hạn thấp hơn cực đại của dữ liệu tương lai → FPR 0,0060 | k = n/2 (quy tắc đa số). **n = 100 giữ nguyên** | Không có tham số phải dò; cùng nguyên tắc vote > ws/2 của Meidan |
| V4 (CK-RQ4) | Sai số tái tạo không đo độ hiếm: gói flood nằm trong dải giá trị benign nên AE tái tạo tốt | Giữ tổ hợp AE nhỏ theo nhóm; thay AE tầng ra bằng bảng xác suất đuôi; điểm = max theo nhóm. **Không dùng NR** | Chọn trong 9 phương án chỉ bằng benign DStrn/DSopt, seed 999 (`22_ck_r2_select_v4.py`): 23/27 phép thử, FPR 0,0015 |
| Đánh giá FL (CK-RQ6) | macro-F1 của AE đơn lẻ dao động vì tcp/udp lúc bắt được lúc không – lỗi CK1 đã xử lý bằng NR | Đo hệ **V3 tại client** (AE liên kết HOẶC NR cục bộ, k = n/2) cho cả FedAvg lẫn mốc tập trung | V3 là bộ phát hiện được triển khai. Số của AE đơn lẻ vẫn báo cáo kèm |
| Kịch bản tấn công FL (CK-RQ6b) | Không làm hại được FedAvg (Δ = +0,014 và +0,152) nên phép so sánh không có ý nghĩa | S1 `data`: trộn **toàn bộ** lưu lượng tấn công của thiết bị. S2 `evade`: thay model chung (γ = Σn/n_m) bằng model có đầu ra hướng về tâm cụm tấn công | Xem mục 3 |

CK2 và benchmark edge giữ nguyên mã mô phỏng/đo, chỉ thay bộ phát hiện bằng V3 vòng 2.

Không dùng n = 20 dù ablation vòng 1 cho FPR 0,0019: đó là chọn tham số theo kết quả test.

## 3. Những gì đã biết trước khi chốt (cần nêu khi báo cáo)

- Toàn bộ kết quả vòng 1, gồm recall và FPR trên test theo thiết bị, và việc flood có ~99,9% gói nguồn mới.
- FL: đã chạy thử trên test với seed 999 và 998 (ngoài 5 seed chính thức), **chỉ với FedAvg**. Hệ V3, trung bình 8 client trung thực: không tấn công 0,998; S1 0,929 và 0,918; S2 0,704 (hệ số 1), 0,676 (×10), 0,623 (×100). Dùng hệ số 1, mức nhẹ nhất.
- Chưa chạy median và trimmed-mean với S1/S2. Chưa chạy V4 v2 trên bất kỳ dữ liệu test nào.

## 4. Giới hạn đã thấy trước

- CK-RQ6(a) dễ đạt hơn khi đo ở mức hệ V3, vì NR xử lý phần khó nhất ở cả hai phía. Do đó phải báo cáo kèm Δ của AE đơn lẻ.
- S2 là tấn công lộ liễu: val loss của client trung thực tăng hàng nghìn lần nên máy chủ có giám sát sẽ nhận ra. Chưa thử tấn công thích nghi nhắm vào median/trimmed-mean.
- V4 v2 có đặc trưng `H_L0.01_weight` trong bảng độ hiếm như mọi đặc trưng khác, nên có thể nhận ra gói nguồn mới ở mức từng gói; khác với NR là không đếm theo cửa sổ riêng.

## 5. Cách chạy

```powershell
.venv\Scripts\python ai/scripts/22_ck_r2_select_v4.py
.venv\Scripts\python ai/scripts/23_ck_r2_run.py ck1 --workers 2
.venv\Scripts\python ai/scripts/23_ck_r2_run.py central --workers 2
.venv\Scripts\python ai/scripts/23_ck_r2_run.py ck3 --workers 4
.venv\Scripts\python ai/scripts/16_ck2_mtd_emulation.py --ck1 CK1r2
.venv\Scripts\python ai/scripts/15_ck1_bench.py --ck1 CK1r2
.venv\Scripts\python ai/scripts/24_ck_r2_aggregate.py
```

Mỗi file kết quả ghi `code_hash` (mã nguồn + cấu hình); script tổng hợp từ chối chạy nếu các lần chạy dùng khác phiên bản.
