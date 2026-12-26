# KỊCH BẢN THUYẾT TRÌNH CUỐI KỲ – DT043-CK (BẢN VÒNG 2)

Hoàng Thanh Trà – MSSV 1150080120 – Lớp 11_ĐHCNPM_2

Thời lượng 5:33, gồm 72 giây demo

Lời thoại trùng ghi chú người nói trong slide `_vong2`. Dài hơn bản vòng 1 khoảng nửa phút vì thêm Slide 13 (vòng 2) và một ít lời ở phần kết luận.

## 1. Chuẩn bị

1. Trong `DT043-CK/src`, bật server rồi chờ ô trạng thái báo «API OK · 9 model»:

```powershell
.venv\Scripts\python -m uvicorn backend.app.main:app --port 8000
```

2. Mở `http://127.0.0.1:8000/` (zoom 125%) và slide có đuôi `_vong2` ở chế độ trình chiếu.
3. Thử trước một lượt: Ennio_Doorbell · gafgyt/tcp phải ra 1947/2000 và k*=50. Nếu ra 1994/2000 thì server đang nạp gói vòng 1; xuất lại gói bằng lệnh sau rồi bật lại server:

```powershell
.venv\Scripts\python ai/scripts/08_export_deploy.py --exp CK1r2
```

4. Khi demo chỉ dùng ba khung đầu trang. Khung «Kết quả thực nghiệm» ở cuối trang mở sẵn bảng vòng 2; nếu được hỏi số vòng 1 thì chọn bảng vòng 1 trong danh sách.
5. Dự phòng nếu server không chạy: chiếu Slide 7 và Slide 11 (ảnh dashboard). Ảnh ở hai slide này trùng số demo.

## 2. Dòng thời gian

Câu trong ngoặc ở cuối Slide 7 và Slide 9 là ghi chú thao tác, không đọc. Nếu đã demo thì ở Slide 9 nói thêm: "Hình này là lượt chạy của vòng 1", vì demo ra 58 lần MTD còn hình ghi 57.

| Thời điểm | Slide / thao tác | Lời thoại |
|---|---|---|
| 0:00–0:12 | Slide 1 · Mở đầu | Em chào thầy và các bạn. Em là Hoàng Thanh Trà. Đây là bài cuối kỳ của đề tài DT043, nâng cấp từ bài giữa kỳ: phát hiện botnet IoT ngay tại edge và Moving Target Defence lai vòng kín. |
| 0:12–0:29 | Slide 2 · Ba lỗ hổng giữa kỳ | Bài giữa kỳ để lại ba lỗ hổng: autoencoder bỏ sót flood tcp/udp của BASHLITE, MTD chưa có vòng kín từ bộ phát hiện, và model phải huấn luyện tập trung. Em nâng cấp theo ba hướng CK1, CK2, CK3, với sáu tiêu chí chốt trước khi chạy và không chỉnh theo kết quả. |
| 0:29–0:47 | Slide 3 · CK1 – nguyên nhân gốc | Nguyên nhân gốc là IP nguồn bị giả mạo: 99,9% gói flood tcp có IP nguồn chưa từng thấy, trong benign chỉ 0,00% đến 2,7%. Một gói như vậy giống gói đầu của một luồng bình thường nên autoencoder bỏ qua; nhưng một chuỗi dài thì benign không bao giờ có, nên cần tín hiệu theo tốc độ. |
| 0:47–1:08 | Slide 4 · CK1 – phương pháp NR | Em thêm bộ đếm độ mới nguồn NR: đếm số gói nguồn mới trong 100 gói gần nhất, cảnh báo khi vượt k sao, chọn chỉ trên benign sao cho không báo động giả. V3 cảnh báo khi V1 int8 hoặc NR cảnh báo; trên edge chỉ cần bộ đệm 100 byte. Em thử thêm V4 – ensemble autoencoder kiểu Kitsune – để xem đổi kiến trúc có tự sửa được không. |
| 1:08–1:24 | Slide 5 · CK1 – kết quả | Trên 45 lần chạy, V3 nâng macro-F1 từ 0,717 lên 0,997, recall tcp và udp lên 1,00, vượt cả Isolation Forest 0,886; Wilcoxon p bằng 0,0020. Còn V4 đổi kiến trúc thì không sửa được tcp/udp: recall chỉ 0,44, tức là thiếu tín hiệu chứ không phải thiếu model. |
| 1:24–1:41 | Slide 6 · CK1 – cái giá | Cái giá là báo động giả: FPR trung bình tăng từ 0,0016 lên 0,0060, vượt mục tiêu 0,005 ở 4 thiết bị, nhiều nhất Samsung, do benign đoạn sau có đợt nhiều nguồn mới hơn đoạn dùng để chọn k sao. Chi phí edge gần như bằng 0: thêm 0,60 micro-giây và 124 byte mỗi thiết bị. |
| 1:41–2:00 | Slide 7 · CK2 – mạng giả lập | CK2 dựng mạng giả lập đúng topology của bài báo chính: tám máy ảo, mục tiêu V8; bảy máy ảo phát lại lưu lượng thật, bộ phát hiện thật kích hoạt shuffle và diversity. Kẻ tấn công né tránh chỉ dùng flood tcp/udp – đúng điểm mù của bản giữa kỳ. Bây giờ em demo. (Alt + Tab sang trình duyệt) |
| 2:00 | DEMO 1/5: Chỉ vào ô trạng thái và bảng «Thiết bị & model» | Backend đã nạp 9 gói V3: mỗi thiết bị một model V1 int8 kèm bộ đếm NR, có kiểm tra SHA-256. Đây là bản V3 của vòng 2, em giải thích ở cuối bài. |
| 2:14 | DEMO 2/5: Chọn Ennio_Doorbell · gafgyt/tcp · 2000 mẫu → «Phát lại» | Phát lại flood tcp của Ennio – đúng loại giữa kỳ bỏ sót hoàn toàn: nay 1947 trên 2000 cửa sổ cảnh báo, lý do NR. 53 cửa sổ đầu chưa báo vì NR chờ đủ 50 gói nguồn mới. |
| 2:29 | DEMO 3/5: Chọn Ennio_Doorbell · benign → «Phát lại» | Còn benign của Ennio: 0 cửa sổ cảnh báo. |
| 2:43 | DEMO 4/5: Khung «Mạng giả lập»: chính sách «Lai – V1», kẻ tấn công «Né tránh», T = 60, seed 7 → «Chạy mô phỏng», bấm «Phát» | Mạng giả lập, kẻ tấn công né tránh, MTD lai dùng V1: kẻ tấn công chiếm được V8 ở bước 198 dù đã có 27 lần MTD (24 do cảnh báo). |
| 2:58 | DEMO 5/5: Đổi sang «Lai – V3» → «Chạy mô phỏng», bấm «Phát», rồi Alt + Tab về PowerPoint (Slide 8) | Đổi sang V3: V8 được giữ suốt 400 bước với 58 lần MTD, 51 lần do cảnh báo. Em quay lại slide. |
| 3:12–3:30 | Slide 8 · CK2 – kết quả | Với kẻ tấn công né tránh, MTD lai dùng V1 để mất V8 ở 88% số lần chạy, lai dùng V3 chỉ 0%; time-based cùng số lần MTD mất 100%. Với kẻ tấn công hỗn hợp, khoảng cách nhỏ hơn: 10% so với 0% – V1 chỉ để lọt những lúc bot đang flood tcp/udp đúng khi đi qua máy ảo mà nó không thấy. |
| 3:30–3:41 | Slide 9 · CK2 – một lần chạy | Cùng một seed: với V1, kẻ tấn công chiếm được V8 ở bước 198 dù đã có 27 lần MTD (24 do cảnh báo); với V3, V8 được giữ suốt 400 bước với 57 lần MTD, 50 lần do cảnh báo. (Dashboard hiện dùng V3 vòng 2: chạy trực tiếp cùng seed này cho 58 lần MTD, 51 lần do cảnh báo.) |
| 3:41–4:18 | Slide 10 · CK3 – học liên kết | CK3: chín gateway học liên kết, scaler và ngưỡng giữ tại chỗ. FedAvg đạt macro-F1 0,701, so với 0,775 khi huấn luyện tập trung – chênh chủ yếu ở vài thiết bị có hành vi khác số đông. Đầu độc dữ liệu của một client gần như không ảnh hưởng: FedAvg +0,014, median +0,030. Khuếch đại cập nhật thì phá hủy model FedAvg – val loss tăng khoảng 572 nghìn lần – nhưng macro-F1 lại dao động từ −0,144 đến +0,339 tùy seed, vì ngưỡng cục bộ biến model hỏng thành thước đo khoảng cách. Median và trimmed-mean giữ model lành. Bài học: máy chủ phải giám sát val loss, không chỉ nhìn macro-F1. |
| 4:18 | Slide 11 · Hệ thống demo | Không có lời thoại, bấm qua: demo đã chiếu trực tiếp. |
| 4:18–4:30 | Slide 12 · Đối chiếu tiêu chí | Đối chiếu tiêu chí chốt trước: đạt 3 trên 7 mục – CK-RQ2, CK-RQ3, CK-RQ5; không đạt CK-RQ1, CK-RQ4, CK-RQ6(a), CK-RQ6(b). Em giữ nguyên tiêu chí và cải tiến bốn mục này ở vòng 2. |
| 4:30–4:58 | Slide 13 · Vòng 2 | Vòng 2 giữ nguyên ngưỡng và sửa nguyên nhân. NR báo theo đa số nên FPR giảm từ 0,0060 xuống 0,0016; V4 chấm thêm độ hiếm, đạt 0,998 mà không cần NR. Với học liên kết, em đo hệ V3 dưới hai tấn công mới: FedAvg giảm rõ, còn median và trimmed-mean gần như không đổi. Kết quả đạt 7 trên 7 mục, nhưng không phải kiểm chứng độc lập vì em đã thấy kết quả vòng 1 trên cùng tập test. Cái giá là NR cảnh báo chậm hơn: 53 đến 56 gói thay vì 6 đến 8. |
| 4:58–5:33 | Slide 14 · Kết luận | Tóm lại: một bộ đếm 100 byte lấp được lỗ hổng lớn nhất của bài giữa kỳ, đổi lại báo động giả tăng, vòng 2 đã khắc phục; bộ phát hiện tốt hơn làm MTD lai vòng kín hiệu quả hơn với kẻ tấn công né tránh; và học liên kết làm được nhưng autoencoder đơn lẻ còn khoảng cách so với huấn luyện tập trung. Hạn chế: chưa có Raspberry Pi thật, vòng 2 chưa kiểm chứng trên dữ liệu mới, NR dựa vào việc kẻ tấn công giả mạo nguồn, và mạng giả lập dùng hằng số giả định. Mã nguồn và hướng dẫn chạy lại có trên GitHub. Em cảm ơn thầy và các bạn đã lắng nghe. |

## 3. Nếu phải gọn trong 5 phút

Bớt năm chỗ dưới đây được khoảng 36 giây, còn khoảng 4:57. Nếu vẫn dài thì bỏ bước demo 3 (benign), thêm 14 giây.

| Chỗ | Bớt gì | Bớt được |
|---|---|---|
| Slide 9 | Bỏ qua cả slide nếu demo đã chạy, vì demo vừa chiếu đúng tình huống này. | 11 giây |
| Slide 8 | Bỏ câu về kẻ tấn công hỗn hợp; số liệu đã có trong bảng trên slide. | 10 giây |
| Slide 10 | Bỏ câu về đầu độc dữ liệu. | 6 giây |
| Slide 10 | Thay đoạn "nhưng macro-F1 lại dao động… thước đo khoảng cách" bằng "mà macro-F1 không cho thấy điều đó". | 5 giây |
| Slide 12 | Chỉ nói "đạt 3 trên 7 mục", không đọc mã từng mục. | 5 giây |

## 4. Kết quả mong đợi khi demo

Kết quả hiện ngay khi bấm «Chạy mô phỏng». Nút «Phát» chỉ để minh họa, chạy khoảng 8 bước mỗi giây (400 bước mất gần 50 giây), nên không cần chờ hết.

| Bước | Kết quả trên màn hình |
|---|---|
| 1. Chỉ vào ô trạng thái và bảng «Thiết bị & model» | «API OK · 9 model»; bảng có 9 dòng V3 (V1 int8 + NR) |
| 2. Chọn Ennio_Doorbell · gafgyt/tcp · 2000 mẫu → «Phát lại» | 1947/2000 cửa sổ cảnh báo; AE 0, NR 1947 (n=100, k*=50); tạo cảnh báo lý do NR và 2 hành động MTD |
| 3. Chọn Ennio_Doorbell · benign → «Phát lại» | 0/2000 cửa sổ cảnh báo |
| 4. Khung «Mạng giả lập»: chính sách «Lai – V1», kẻ tấn công «Né tránh», T = 60, seed 7 → «Chạy mô phỏng», bấm «Phát» | V8 bị chiếm ở bước 198; 27 lần MTD (sự kiện 24, chu kỳ 3, vô ích 6) |
| 5. Đổi sang «Lai – V3» → «Chạy mô phỏng», bấm «Phát», rồi Alt + Tab về PowerPoint (Slide 8) | Giữ được V8 trong 400 bước; 58 lần MTD (sự kiện 51, chu kỳ 7, vô ích 14) |

## 5. Số liệu cần nhớ

Cả hai vòng đều chạy 9 thiết bị × 5 seed = 45 lần. Nêu số thì nói rõ là vòng nào. Slide 2 nói sáu tiêu chí, Slide 12 nói bảy mục, vì CK-RQ6 có hai phần (a) và (b).

| Mục | Vòng 1 | Vòng 2 |
|---|---|---|
| Tiêu chí | Đạt 3/7, theo tiêu chí chốt trước | Đạt 7/7, ngưỡng không đổi, không phải kiểm chứng độc lập |
| Nguyên nhân gốc | 99,9% gói flood tcp có IP nguồn mới; benign 0,00%–2,7% | Như vòng 1 |
| NR cảnh báo khi | Có từ k* gói nguồn mới trên 100 (k* = 2–7) | Có từ 50 gói nguồn mới trên 100 |
| macro-F1 của V3 | 0,717 (V1 int8) → 0,997; Isolation Forest 0,886 | 0,998 |
| V3 > V1 int8 | p = 0,0020, thắng 9/9 thiết bị | p = 0,0020, thắng 9/9 thiết bị |
| FPR của V3 | 0,0016 (V1 int8) → 0,0060 | 0,0016 |
| Recall tcp / udp của V3 | 1,00 / 1,00 (V1 int8: 0,49 / 0,49) | 1,00 / 1,00 |
| Số gói tới cảnh báo, tcp / udp | 6 / 8 | 53 / 56 |
| V4, không dùng NR | macro-F1 0,717; p = 0,63 so với V1 | macro-F1 0,998; p = 0,0039 so với V1 |
| NR thêm trên edge | +0,60 µs p95, 124 B | +0,41 µs p95, 124 B |
| CK2, né tránh, lai T = 60 | ASR: V1 0,877 · V3 0,003 · không MTD 1,000 | ASR: V3 0,000 |
| CK3, FedAvg so với tập trung | 0,701 so với 0,775 (AE đơn lẻ) | 0,998 so với 0,999 (hệ V3) |
| CK3, Δ macro-F1 khi có client độc hại | FedAvg +0,014 (đầu độc), +0,152 (khuếch đại) | FedAvg −0,073 (S1), −0,297 (S2); median và trimmed-mean \|Δ\| ≤ 0,0005 |

## 6. Câu hỏi có thể gặp

Bộ đầy đủ 61 câu nằm ở tệp hỏi – đáp `_vong2`.

**H: Vòng 2 đạt 7/7, có phải chỉnh cho đến khi đạt không?**

Đ: Bảy ngưỡng giữ nguyên, quy trình viết ra trước khi chạy và mỗi ma trận chỉ chạy một lần trên 5 seed chính thức. Nhưng em thiết kế vòng 2 sau khi đã thấy kết quả vòng 1 trên cùng tập test, nên đó không phải kiểm chứng độc lập. Theo tiêu chí chốt trước, kết quả vẫn là 3/7.

**H: NR có dễ bị né không?**

Đ: Có. Kẻ tấn công có thể không giả mạo nguồn, hoặc giữ gói nguồn mới dưới 50% (vòng 1: dưới 2–7%). Không giả mạo thì dễ truy vết, chặn theo IP. NR không thay autoencoder mà bổ sung.

**H: Sao không hạ ngưỡng autoencoder cho bắt tcp/udp?**

Đ: Giữa kỳ đã thử hậu kiểm: ngưỡng p75 bắt được nhưng cần cửa sổ ~1400 mẫu và FPR ~0,02. NR bắt sau hơn 50 gói với chi phí gần bằng 0.

**H: Vì sao FPR của V3 vượt 0,005?**

Đ: Đó là vòng 1: k sao chọn để FPR = 0 trên DSopt, nhưng đoạn benign test có đợt nhiều nguồn mới dày hơn, nên FPR lên 0,0060. Vòng 2, NR chỉ báo khi ít nhất một nửa số gói đến từ nguồn mới: FPR còn 0,0016, đổi lại cảnh báo chậm hơn.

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
