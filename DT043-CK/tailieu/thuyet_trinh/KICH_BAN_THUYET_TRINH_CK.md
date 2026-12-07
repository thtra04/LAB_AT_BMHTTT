# KỊCH BẢN THUYẾT TRÌNH CUỐI KỲ – DT043-CK (~5 phút, có demo)

Sinh tự động bởi `report/build_ck_video.py` từ cùng dòng thời gian với video mẫu; lời thoại trùng ghi chú người nói trong slide. Sinh viên: Hoàng Thanh Trà – 1150080120 – 11_ĐHCNPM_2.

## 1. Chuẩn bị trước khi quay

1. Trong `DT043-CK/src`: `.venv\Scripts\python -m uvicorn backend.app.main:app --port 8000`, chờ ô trạng thái báo 9 model.
2. Mở `http://127.0.0.1:8000/` (zoom 125%) và slide `SlideThuyetTrinh_CK_…pptx` ở chế độ trình chiếu.
3. Dự phòng nếu server không chạy: chiếu Slide 7 và Slide 11 (ảnh dashboard) và đọc kết quả ở mục 3.

## 2. Dòng thời gian

| Thời điểm | Slide / thao tác | Lời thoại |
|---|---|---|
| 0:00–0:12 | **Slide 1** · Mở đầu | Em chào thầy và các bạn. Em là Hoàng Thanh Trà. Đây là bài cuối kỳ của đề tài DT043, nâng cấp từ bài giữa kỳ: phát hiện botnet IoT ngay tại edge và Moving Target Defence lai vòng kín. |
| 0:12–0:29 | **Slide 2** · Ba lỗ hổng giữa kỳ | Bài giữa kỳ để lại ba lỗ hổng: autoencoder bỏ sót flood tcp/udp của BASHLITE, MTD chưa có vòng kín từ bộ phát hiện, và model phải huấn luyện tập trung. Em nâng cấp theo ba hướng CK1, CK2, CK3, với sáu tiêu chí chốt trước khi chạy và không chỉnh theo kết quả. |
| 0:29–0:47 | **Slide 3** · CK1 – nguyên nhân gốc | Nguyên nhân gốc là IP nguồn bị giả mạo: 99,9% gói flood tcp có IP nguồn chưa từng thấy, trong benign chỉ 0,00% đến 2,7%. Một gói như vậy giống gói đầu của một luồng bình thường nên autoencoder bỏ qua; nhưng một chuỗi dài thì benign không bao giờ có, nên cần tín hiệu theo tốc độ. |
| 0:47–1:08 | **Slide 4** · CK1 – phương pháp NR | Em thêm bộ đếm độ mới nguồn NR: đếm số gói nguồn mới trong 100 gói gần nhất, cảnh báo khi vượt k sao, chọn chỉ trên benign sao cho không báo động giả. V3 cảnh báo khi V1 int8 hoặc NR cảnh báo; trên edge chỉ cần bộ đệm 100 byte. Em thử thêm V4 – ensemble autoencoder kiểu Kitsune – để xem đổi kiến trúc có tự sửa được không. |
| 1:08–1:24 | **Slide 5** · CK1 – kết quả | Trên 45 lần chạy, V3 nâng macro-F1 từ 0,717 lên 0,997, recall tcp và udp lên 1,00, vượt cả Isolation Forest 0,886; Wilcoxon p bằng 0,0020. Còn V4 đổi kiến trúc thì không sửa được tcp/udp: recall chỉ 0,44, tức là thiếu tín hiệu chứ không phải thiếu model. |
| 1:24–1:41 | **Slide 6** · CK1 – cái giá | Cái giá là báo động giả: FPR trung bình tăng từ 0,0016 lên 0,0060, vượt mục tiêu 0,005 ở 4 thiết bị, nhiều nhất Samsung, do benign đoạn sau có đợt nhiều nguồn mới hơn đoạn dùng để chọn k sao. Chi phí edge gần như bằng 0: thêm 0,60 micro-giây và 124 byte mỗi thiết bị. |
| 1:41–2:00 | **Slide 7** · CK2 – mạng giả lập | CK2 dựng mạng giả lập đúng topology của bài báo chính: tám máy ảo, mục tiêu V8; bảy máy ảo phát lại lưu lượng thật, bộ phát hiện thật kích hoạt shuffle và diversity. Kẻ tấn công né tránh chỉ dùng flood tcp/udp – đúng điểm mù của bản giữa kỳ. Bây giờ em demo. (Alt + Tab sang trình duyệt) |
| 2:00 | **DEMO 1/5:** Chỉ vào ô trạng thái và bảng «Thiết bị & model» | Backend đã nạp 9 gói V3: mỗi thiết bị một model V1 int8 kèm bộ đếm NR, có kiểm tra SHA-256. |
| 2:14 | **DEMO 2/5:** Chọn Ennio_Doorbell · gafgyt/tcp · 2000 mẫu → «Phát lại» | Phát lại flood tcp của Ennio – đúng loại giữa kỳ bỏ sót hoàn toàn: nay 1994 trên 2000 cửa sổ cảnh báo, lý do NR. |
| 2:28 | **DEMO 3/5:** Chọn Ennio_Doorbell · benign → «Phát lại» | Còn benign của Ennio: 0 cửa sổ cảnh báo. |
| 2:43 | **DEMO 4/5:** Khung «Mạng giả lập»: lai V1, kẻ tấn công né tránh → «Mô phỏng», bấm «Phát» | Mạng giả lập, kẻ tấn công né tránh, MTD lai dùng V1: kẻ tấn công chiếm được V8 ở bước 198 dù đã có 27 lần MTD (24 do cảnh báo). |
| 2:57 | **DEMO 5/5:** Đổi sang lai V3 → «Mô phỏng», bấm «Phát», rồi Alt + Tab về PowerPoint (Slide 8) | Đổi sang V3: V8 được giữ suốt 400 bước với 57 lần MTD, 50 lần do cảnh báo. Em quay lại slide. |
| 3:12–3:30 | **Slide 8** · CK2 – kết quả | Với kẻ tấn công né tránh, MTD lai dùng V1 để mất V8 ở 88% số lần chạy, lai dùng V3 chỉ 0%; time-based cùng số lần MTD mất 100%. Với kẻ tấn công hỗn hợp, khoảng cách nhỏ hơn: 10% so với 0% – V1 chỉ để lọt những lúc bot đang flood tcp/udp đúng khi đi qua máy ảo mà nó không thấy. |
| 3:30–3:41 | **Slide 9** · CK2 – một lần chạy | Cùng một seed: với V1, kẻ tấn công chiếm được V8 ở bước 198 dù đã có 27 lần MTD (24 do cảnh báo); với V3, V8 được giữ suốt 400 bước với 57 lần MTD, 50 lần do cảnh báo. |
| 3:41–4:18 | **Slide 10** · CK3 – học liên kết | CK3: chín gateway học liên kết, scaler và ngưỡng giữ tại chỗ. FedAvg đạt macro-F1 0,701, so với 0,775 khi huấn luyện tập trung – chênh chủ yếu ở vài thiết bị có hành vi khác số đông. Đầu độc dữ liệu của một client gần như không ảnh hưởng: FedAvg +0,014, median +0,030. Khuếch đại cập nhật thì phá hủy model FedAvg – val loss tăng khoảng 572 nghìn lần – nhưng macro-F1 lại dao động từ −0,144 đến +0,339 tùy seed, vì ngưỡng cục bộ biến model hỏng thành thước đo khoảng cách. Median và trimmed-mean giữ model lành. Bài học: máy chủ phải giám sát val loss, không chỉ nhìn macro-F1. |
| 4:18–4:30 | **Slide 12** · Đối chiếu tiêu chí | Đối chiếu tiêu chí chốt trước: đạt 3 trên 7 mục – CK-RQ2, CK-RQ3, CK-RQ5; không đạt CK-RQ1, CK-RQ4, CK-RQ6(a), CK-RQ6(b). Em giữ nguyên tiêu chí, nguyên nhân phân tích trong báo cáo. |
| 4:30–5:00 | **Slide 13** · Kết luận | Tóm lại: một bộ đếm 100 byte lấp được lỗ hổng lớn nhất của bài giữa kỳ, đổi lại báo động giả tăng; bộ phát hiện tốt hơn làm MTD lai vòng kín hiệu quả hơn với kẻ tấn công né tránh; và học liên kết làm được nhưng còn khoảng cách so với huấn luyện tập trung. Hạn chế: chưa có Raspberry Pi thật, NR dựa vào việc kẻ tấn công giả mạo nguồn, và mạng giả lập dùng hằng số giả định. Mã nguồn và hướng dẫn chạy lại có trên GitHub. Em cảm ơn thầy và các bạn đã lắng nghe. |

## 3. Kết quả mong đợi khi demo

| Bước | Kết quả trên màn hình |
|---|---|
| 1. Chỉ vào ô trạng thái và bảng «Thiết bị & model» | 9 model V3 (V1 int8 + NR), 0 lỗi gói |
| 2. Chọn Ennio_Doorbell · gafgyt/tcp · 2000 mẫu → «Phát lại» | 1994/2000 cửa sổ cảnh báo; AE 0, NR 1994; lý do NR |
| 3. Chọn Ennio_Doorbell · benign → «Phát lại» | 0/2000 cửa sổ cảnh báo |
| 4. Khung «Mạng giả lập»: lai V1, kẻ tấn công né tránh → «Mô phỏng», bấm «Phát» | kẻ tấn công chiếm được V8 ở bước 198 dù đã có 27 lần MTD (24 do cảnh báo) |
| 5. Đổi sang lai V3 → «Mô phỏng», bấm «Phát», rồi Alt + Tab về PowerPoint (Slide 8) | V8 được giữ suốt 400 bước với 57 lần MTD, 50 lần do cảnh báo |

## 4. Số liệu cần nhớ

| Mục | Giá trị |
|---|---|
| Ma trận CK1 | 9 thiết bị × 5 seed = 45 lần chạy, 13 cấu hình trên cùng lưới đánh giá |
| Nguyên nhân gốc | 99,9% gói tcp flood có IP nguồn mới; benign 0,00%–2,7% |
| V1 int8 → V3 | macro-F1 0,717 → 0,997 · TPR 0,829 → 1,000 · FPR 0,0016 → 0,0060 |
| Recall tcp / udp của V3 | 1,000 / 1,000 (V1 int8: 0,49 / 0,49) |
| Isolation Forest / V4 int8 | macro-F1 0,886 / 0,620 |
| Wilcoxon V3 > V1 int8 | p = 0,0020, thắng 9/9 thiết bị |
| Chi phí NR ở edge | +0,60 µs p95, 124 B trạng thái |
| CK2 né tránh, lai T=60 | ASR V1 0,877 · V3 0,003 · không MTD 1,000 |
| CK3 | FedAvg 0,701 vs tập trung 0,775 |
| Tiêu chí | đạt 3/7 |

## 5. Câu hỏi có thể gặp

**H: NR có dễ bị né không?**

Đ: Có, nếu kẻ tấn công không giả mạo nguồn hoặc flood chậm dưới k sao trên 100 gói. Khi đó flood quay lại vùng mà autoencoder thấy được, và không giả mạo thì dễ truy vết, chặn theo IP. NR không thay autoencoder mà bổ sung.

**H: Sao không hạ ngưỡng autoencoder cho bắt tcp/udp?**

Đ: Giữa kỳ đã thử hậu kiểm: ngưỡng p75 bắt được nhưng cần cửa sổ ~1400 mẫu và FPR ~0,02. NR bắt sau vài chục gói với chi phí gần bằng 0.

**H: Vì sao FPR của V3 vượt 0,005?**

Đ: k sao chọn để FPR = 0 trên DSopt, nhưng đoạn benign test có đợt nhiều nguồn mới dày hơn – trôi phân phối theo thời gian. Em không chỉnh k sao hay tiêu chí sau khi thấy kết quả; hướng tiếp là hiệu chỉnh k sao trên nhiều đoạn benign.

**H: Mạng giả lập có phải mạng thật không?**

Đ: Không. Đó là mô phỏng sự kiện rời rạc trong bộ nhớ: topology và ASP lấy từ bài báo, lưu lượng là N-BaIoT phát lại, bộ phát hiện là model thật. Không có gói tin thật nào được gửi.

**H: Sao shuffle một mình gần như vô dụng, trái với bài báo?**

Đ: Bài báo đánh giá tĩnh bằng chỉ số rủi ro. Trong vòng kín, shuffle chỉ làm bot mất chỗ đứng với xác suất 0,5 và có thể dời máy bị chiếm tới gần mục tiêu; diversity tái tạo hệ thống nên xóa hẳn. Ngoài ra lần chạy đầu em phát hiện phép shuffle tổng quát hóa từ ví dụ của bài báo làm đứt vĩnh viễn đường tới mục tiêu – kết quả đẹp giả tạo – nên em đổi sang shuffle hoán đổi vị trí, giữ nguyên độ khó của đồ thị, và ghi rõ trong nhật ký.

**H: So với bài báo chính thì đóng góp là gì?**

Đ: Bài báo chỉ có MTD theo thời gian và không có bộ phát hiện. Em giữ topology, CVE, ASP của bài và thêm vòng kín: detector thật → MTD sự kiện, rồi so sánh ở cùng số lần MTD.

**H: Học liên kết có bảo đảm riêng tư không?**

Đ: Chỉ giảm việc gửi dữ liệu thô; trọng số vẫn có thể rò thông tin. Em chưa dùng differential privacy hay mã hóa – nằm trong hướng phát triển.

**H: Sao không chạy trên Raspberry Pi?**

Đ: Em không có phần cứng nên dùng profile edge giả lập 1 lõi E-core như giữa kỳ; biên an toàn lớn nhưng chưa đo trực tiếp, em ghi rõ trong hạn chế.

