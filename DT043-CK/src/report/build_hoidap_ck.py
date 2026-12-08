"""Sinh bộ câu hỏi dự kiến khi bảo vệ bài cuối kỳ DT043-CK (kèm trả lời ngắn để nói + chi tiết khi bị hỏi sâu).

Chạy tại DT043-CK/src (Python hệ thống hoặc .venv, cần python-docx + pandas):
    python report/build_hoidap_ck.py
Đầu ra: ../tailieu/thuyet_trinh/HOI_DAP_CK.md và HoiDap_CK_DT043_1150080120_HoangThanhTra.docx
Số liệu lấy từ báo cáo cuối kỳ, results/tables/ck*_*.csv và tailieu/NHAT_KY_CK.md (đã đối chiếu tay ngày 08/12/2026).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DOCS = HERE.parent.parent / "tailieu" / "thuyet_trinh"
OUT_MD = DOCS / "HOI_DAP_CK.md"
OUT_DOCX = DOCS / "HoiDap_CK_DT043_1150080120_HoangThanhTra.docx"

STAR = {1: "★ hay gặp", 2: "★★ hỏi sâu", 3: "★★★ câu khó / bẫy"}

# Mỗi câu: (mã, mức, câu hỏi, trả lời ngắn để nói, [chi tiết khi hỏi thêm], chỉ vào đâu)
SECTIONS = [
    ("A. Tổng quan và phương pháp", [
        ("A1", 1, "Bài cuối kỳ nâng cấp gì so với giữa kỳ?",
         "Giữa kỳ để lại 3 lỗ hổng: autoencoder bỏ sót flood tcp/udp của BASHLITE, MTD chưa có vòng kín từ bộ phát hiện, "
         "và model phải huấn luyện tập trung. Cuối kỳ em làm 3 hướng tương ứng: CK1 thêm bộ đếm độ mới nguồn NR thành V3, "
         "CK2 dựng mạng giả lập theo topology bài báo chính để bộ phát hiện thật kích hoạt MTD, CK3 cho 9 gateway học liên kết.",
         ["Giữa kỳ: recall gafgyt/tcp và udp chỉ 0,42–0,47, TPR toàn cục 0,82; đạt 1/6 tiêu chí (chỉ tiêu chí edge).",
          "Cuối kỳ: 3 hướng CK1, CK2, CK3 + nâng cấp hệ thống demo 4 tầng; 7 mục tiêu chí chốt trước, đạt 3/7."],
         "Slide 2"),
        ("A2", 1, "Đóng góp mới của bài là gì?",
         "Thứ nhất, em tìm ra nguyên nhân gốc của lỗi tcp/udp bằng dữ liệu và sửa bằng một bộ đếm 100 byte: macro-F1 0,717 lên 0,997. "
         "Thứ hai, mô phỏng MTD lai vòng kín với bộ phát hiện thật trên topology của bài báo. Thứ ba, học liên kết có chống đầu độc, "
         "kèm phát hiện là macro-F1 phía client có thể che giấu một model đã bị phá hủy.",
         ["Hai phát hiện về phương pháp: phép shuffle suy ra từ ví dụ của bài báo suy biến khi lặp lại (cho ASR = 0 giả); "
          "macro-F1 phía client che model FedAvg hỏng.",
          "Hệ thống 4 tầng nâng cấp: gói V3 có SHA-256, API /api/emulation, dashboard mạng giả lập; 92 test tự động."],
         "Slide 2, mục 1.4 báo cáo"),
        ("A3", 2, "Chỉ đạt 3/7 tiêu chí, vậy bài có thất bại không?",
         "Dạ không ạ. Tiêu chí được chốt trước và khá chặt, em báo cáo nguyên trạng thay vì nới sau khi thấy kết quả. "
         "CK-RQ1 trượt chỉ vì FPR 0,0060 so với ngưỡng 0,005, phần recall thì đạt ở cả 9/9 thiết bị. "
         "Các tiêu chí trượt còn lại đều cho bài học: đổi kiến trúc không sửa được lỗi, dữ liệu non-IID làm FedAvg kém, "
         "và macro-F1 không phản ánh model hỏng.",
         ["Đạt: CK-RQ2 (V3 > V1, p = 0,002), CK-RQ3 (chi phí edge), CK-RQ5 (MTD lai V3).",
          "Không đạt: CK-RQ1 (FPR), CK-RQ4 (V4 không hơn V1, p = 0,63), CK-RQ6(a) (FedAvg kém tập trung 0,074), CK-RQ6(b).",
          "Giữa kỳ đạt 1/6, cuối kỳ đạt 3/7. Sửa tiêu chí sau khi thấy kết quả là p-hacking, làm kết quả mất giá trị."],
         "Slide 12"),
        ("A4", 3, "Làm sao chứng minh tiêu chí được chốt trước khi chạy?",
         "Nhật ký ghi file tiêu chí chốt lúc 15:17 ngày 07/12, trước lần chạy CK1 đầu tiên lúc 15:21, kèm mã SHA-256 của file. "
         "Mã đó đến giờ vẫn khớp, tức là file không bị sửa sau đó. Em thừa nhận đây là dấu thời gian em tự ghi; "
         "lần sau em sẽ commit tiêu chí lên git trước khi chạy để có bằng chứng độc lập.",
         ["SHA-256: 313daa29…5039e (tailieu/NHAT_KY_CK.md, bước 2). Kiểm tra lại: sha256sum tailieu/docs/tieu_chi_thanh_cong_CK.md.",
          "Những chỗ văn bản tiêu chí chưa rõ được chốt cách đọc chặt hơn trong 19_ck_criteria.py trước khi chạy CK2, CK3 "
          "(CK-RQ5 phải đạt cả 4 cấu hình; CK-RQ6(b) phải đạt cả 2 kịch bản).",
          "Trước khi chốt chỉ xem thống kê mô tả tỉ lệ gói nguồn mới của 3 thiết bị, chưa chạy bộ phát hiện mới nào trên test."],
         "tailieu/NHAT_KY_CK.md"),
        ("A5", 2, "Vì sao dùng macro-F1 mà không dùng accuracy?",
         "Vì dữ liệu lệch lớp rất nặng: mẫu tấn công nhiều hơn benign nhiều lần, đoán toàn bộ là tấn công cũng được accuracy cao. "
         "Macro-F1 lấy trung bình F1 của lớp benign và lớp tấn công nên phạt cả bỏ sót lẫn báo động giả. "
         "Em báo cáo kèm TPR, FPR, MCC và recall theo từng loại tấn công.",
         ["Ví dụ Ennio: benign chỉ khoảng 39 nghìn dòng, trong khi 5 loại tấn công BASHLITE có khoảng 316 nghìn dòng (gấp 8 lần); "
          "benign còn bị chia tiếp thành train, opt, test."],
         "Bảng 4 báo cáo"),
        ("A6", 2, "Vì sao dùng kiểm định Wilcoxon và hiệu chỉnh Holm? p = 0,002 nghĩa là gì?",
         "Em so sánh ghép cặp theo 9 thiết bị, mỗi thiết bị lấy trung bình 5 seed; mẫu nhỏ và không chắc phân phối chuẩn "
         "nên dùng Wilcoxon thay vì t-test. Với 9 thiết bị, p nhỏ nhất có thể của kiểm định một phía là 1/512 ≈ 0,002, "
         "đạt được khi V3 thắng ở cả 9/9 thiết bị. CK1 có 10 phép so sánh nên em hiệu chỉnh Holm; sau hiệu chỉnh V3 > V1 int8 vẫn có p = 0,0195 < 0,05.",
         ["V3 > V1 fp32: p = 0,0039 (Holm 0,035).",
          "CK2, CK3 là phân tích mô tả với KTC 95% (CK2 dùng KTC Wilson cho tỉ lệ)."],
         "Bảng 7 báo cáo"),
        ("A7", 2, "Chống rò rỉ dữ liệu thế nào?",
         "Benign của mỗi thiết bị chia theo thời gian thành train, opt, test, có vùng đệm 500 dòng và xóa dòng test trùng train. "
         "Scaler chỉ fit trên train; mọi ngưỡng gồm tr*, ws*, k* và số bước xác nhận của MTD đều chọn chỉ trên benign. "
         "Không dùng dữ liệu tấn công để chọn bất kỳ tham số nào.",
         ["Kiểm tra tái lập: chấm V1 trên lưới đánh giá giữa kỳ cho đúng macro-F1 giữa kỳ ở cả 45 lần chạy (|Δ| = 0).",
          "Mọi cấu hình CK1 chấm trên cùng một lưới vị trí L = max(ws*, n) để so sánh công bằng."],
         "Mục 2.2, 3.9 báo cáo"),
    ]),
    ("B. Kiến thức nền (thầy có thể hỏi lại)", [
        ("B1", 1, "N-BaIoT là bộ dữ liệu gì?",
         "N-BaIoT là bộ dữ liệu công khai năm 2018, ghi lưu lượng của 9 thiết bị IoT thật bị nhiễm Mirai và BASHLITE: "
         "7,06 triệu dòng, mỗi dòng 115 đặc trưng thống kê luồng. Giấy phép CC BY 4.0 trên UCI.",
         ["Mirai 5 loại: ack, scan, syn, udp, udpplain. BASHLITE (gafgyt) 5 loại: combo, junk, scan, tcp, udp.",
          "Ennio Doorbell và Samsung Webcam chỉ có BASHLITE, 7 thiết bị còn lại có đủ 10 loại."],
         "Mục 2.2 báo cáo"),
        ("B2", 1, "Autoencoder phát hiện tấn công như thế nào?",
         "Autoencoder chỉ học trên lưu lượng benign để tái tạo lại đầu vào. Lưu lượng khác benign sẽ tái tạo kém, sai số MSE cao. "
         "Mẫu có MSE vượt ngưỡng tr* = mean + std trên tập opt thì bật cờ; cửa sổ ws* mẫu liên tiếp mà đa số có cờ thì cảnh báo, "
         "ws* là cửa sổ nhỏ nhất cho FPR = 0 trên tập opt.",
         ["V1 là AE nhẹ 115-32-8-32-115, 8.059 tham số, bản int8 15,3 KB. B0 là AE của Meidan, 36.876 tham số."],
         "Mục 2.3 báo cáo"),
        ("B3", 1, "AfterImage và đặc trưng H_L0.01_weight là gì?",
         "AfterImage là bộ trích đặc trưng của Kitsune mà N-BaIoT dùng: với mỗi gói, nó cập nhật thống kê có suy giảm theo thời gian "
         "trên 5 cửa sổ, nhóm theo IP nguồn, cặp MAC–IP, kênh và socket. H_L0.01_weight là số gói đã thấy từ IP nguồn của gói hiện tại "
         "trong khoảng 100 giây gần nhất; giá trị xấp xỉ 1 nghĩa là IP nguồn này chưa từng thấy.",
         ["5 hệ số suy giảm λ = 5; 3; 1; 0,1; 0,01. λ = 0,01 tương ứng cửa sổ khoảng 100 s."],
         "Mục 3.1 báo cáo"),
        ("B4", 1, "Moving Target Defence là gì?",
         "MTD là chủ động thay đổi bề mặt tấn công để thông tin kẻ tấn công đã thu thập trở nên lỗi thời. "
         "Ba kỹ thuật chính trong bài báo: shuffle là đổi vị trí hoặc địa chỉ, diversity là đổi hệ điều hành, "
         "redundancy là nhân bản VM. MTD có thể chạy theo thời gian, theo sự kiện, hoặc lai cả hai.",
         ["Bài báo chính (Masud 2025) chỉ đánh giá MTD theo thời gian, không có bộ phát hiện kích hoạt."],
         "Mục 2.1 báo cáo"),
        ("B5", 2, "THARM và ASP là gì?",
         "THARM là mô hình đồ thị tấn công phân cấp có yếu tố thời gian: lớp trên là các VM và đường kết nối, lớp dưới là lỗ hổng "
         "hệ điều hành và dịch vụ trên từng VM. ASP là xác suất tấn công thành công một VM, tính từ điểm khai thác của các CVE trên VM đó.",
         ["Topology của bài: 8 VM trên 4 host, lối vào A, mục tiêu V8, 32 CVE (18 lỗ hổng HĐH + 14 lỗ hổng dịch vụ).",
          "Em tính ASP = 1 − Π(1 − E) theo các lỗ hổng; công thức in trong Eq. 1 của bài có thể ra số âm nên không dùng nguyên văn "
          "(đã ghi trong tharm.py, giữa kỳ tái lập rủi ro mức VM sai lệch ±0,01)."],
         "Slide 7"),
    ]),
    ("C. CK1 – bắt flood tcp/udp giả mạo nguồn", [
        ("C1", 1, "Vì sao autoencoder bỏ sót flood tcp/udp?",
         "Vì flood tcp/udp của BASHLITE giả mạo IP nguồn ngẫu nhiên: 99,89% gói có IP nguồn chưa từng thấy, trong khi benign test "
         "chỉ 0–2,7% và các loại tấn công khác dưới 0,01%. Mỗi gói như vậy giống hệt gói đầu tiên của một luồng benign mới, "
         "MSE thấp nên AE bỏ qua. Nhưng một chuỗi dài gói nguồn mới thì benign không bao giờ có, nên cần tín hiệu theo tốc độ.",
         ["Cả đoạn flood khoảng 90 nghìn dòng chỉ có khoảng 100 vector khác nhau, nên AE hoặc bắt gần hết hoặc bỏ gần hết."],
         "Slide 3, Hình 2"),
        ("C2", 1, "Bộ đếm độ mới nguồn NR hoạt động thế nào?",
         "Mỗi gói bật cờ nguồn mới nếu H_L0.01_weight < 1,5. NR đếm số cờ trong 100 gói gần nhất và cảnh báo khi số đếm ≥ k*. "
         "k* chọn chỉ trên benign: bằng số đếm lớn nhất trên tập opt cộng 1, nên FPR trên tập opt bằng 0. "
         "V3 cảnh báo khi V1 int8 hoặc NR cảnh báo.",
         ["k* theo thiết bị từ 2 đến 7 (seed 42); Ecobee cao nhất (7) vì benign của nó có 2,6% gói nguồn mới.",
          "Trên edge: một bộ đệm vòng 100 byte (nén được 100 bit) và một bộ đếm; mỗi gói 1 phép so sánh, 1 cộng, 1 trừ."],
         "Slide 4"),
        ("C3", 2, "Vì sao chọn ngưỡng 1,5 và cửa sổ n = 100?",
         "Gói đầu tiên từ một IP có weight xấp xỉ 1, gói thứ hai xấp xỉ 2, nên 1,5 là điểm giữa; em chọn theo ý nghĩa của đặc trưng, "
         "không dò trên dữ liệu test. n = 100 em chốt trước khi chạy; các giá trị 20, 50, 200, 500 chỉ chạy để báo cáo độ nhạy.",
         [],
         "Mục 3.2 báo cáo"),
        ("C4", 3, "Ablation cho thấy n = 20 có FPR 0,0019. Sao không chọn n = 20 để đạt CK-RQ1?",
         "Đúng là với n = 20, FPR 0,0019 và macro-F1 0,998, sẽ đạt tiêu chí. Nhưng n đã chốt trước; chọn lại n sau khi nhìn kết quả test "
         "là tối ưu trên tập test, kết quả sẽ không còn khách quan. Cách đúng là chọn n trên một đoạn benign kiểm định riêng, "
         "em đưa vào hướng phát triển.",
         ["Ablation (TB thiết bị × seed): n = 20 → FPR 0,0019; 50 → 0,0032; 100 → 0,0060; 200 → 0,0142; 500 → 0,0220; recall tcp/udp luôn 1,00.",
          "Giải thích của em: cửa sổ càng lớn càng cộng dồn các gói nguồn mới rải rác của benign test, trong khi k* chọn trên tập opt "
          "(ít nguồn mới) không tăng tương ứng."],
         "Slide 15, Bảng 8"),
        ("C5", 1, "Vì sao FPR của V3 vượt 0,005?",
         "k* được chọn để FPR = 0 trên tập opt, nhưng đoạn benign test nằm sau theo thời gian và có những đợt nhiều nguồn mới dày hơn: "
         "trôi phân phối. Thiết bị nào benign rất ít nguồn mới thì k* nhỏ, chỉ 2 đến 4, nên nhạy với các đợt đó. "
         "Em không chỉnh k* hay tiêu chí sau khi thấy kết quả.",
         ["FPR trung bình: V1 int8 0,0016 → V3 0,0060. V3 vượt 0,005 ở 4 thiết bị: Samsung 0,0156 (riêng V1 đã 0,0104), "
          "Danmini 0,0139, SH-1002 0,0097, Ennio 0,0081.",
          "Mức tăng FPR có ý nghĩa trước hiệu chỉnh (p = 0,016), sau Holm p = 0,11.",
          "Hướng sửa: chọn k* trên nhiều đoạn benign, hoặc cập nhật k* trực tuyến."],
         "Slide 6, Bảng 5–6"),
        ("C6", 2, "Sao không hạ ngưỡng autoencoder để bắt tcp/udp, thay vì thêm NR?",
         "Giữa kỳ em đã hậu kiểm: hạ ngưỡng xuống phân vị 75 thì bắt được, nhưng cần cửa sổ khoảng 1.400 mẫu và FPR lên khoảng 0,02. "
         "NR bắt sau vài gói với chi phí gần như bằng 0.",
         ["Độ trễ phát hiện (trung vị): gafgyt/tcp V1 int8 239 gói (khi bắt được) → V3 6 gói; gafgyt/udp 58 → 8 gói."],
         "Mục 3.9 báo cáo"),
        ("C7", 2, "Chỉ dùng NR một mình được không? NR có còn là AI không?",
         "NR một mình chỉ có macro-F1 0,273, TPR 0,317, vì nó chỉ bắt flood giả mạo nguồn; 8 loại tấn công còn lại vẫn nhờ AE. "
         "Hai thành phần bổ sung cho nhau. NR là một quy tắc thống kê đơn giản, tham số học từ benign; V3 là hệ lai giữa model và quy tắc. "
         "Bài học là tín hiệu đúng quan trọng hơn model to: ghép NR vào model nào cũng sửa được lỗi.",
         ["B0 + NR 0,998; IF + NR 0,963; V4 int8 + NR 0,799; V3 0,997."],
         "Bảng 4 báo cáo"),
        ("C8", 3, "Kẻ tấn công có né được NR không?",
         "Có, theo hai cách. Một là không giả mạo nguồn; khi đó flood dễ truy vết và chặn theo IP, và trong dữ liệu, các flood không "
         "giả mạo nguồn như của Mirai đều bị AE bắt với recall gần 1. Hai là flood thật chậm, dưới k* gói nguồn mới trên 100 gói, tức chỉ vài phần trăm lưu lượng, "
         "flood khi đó rất yếu. Em chưa thử trực tiếp một kẻ tấn công thích nghi, đây là hạn chế em đã ghi.",
         ["Đây là đánh đổi có chủ đích: NR buộc kẻ tấn công từ bỏ giả mạo nguồn, thứ giúp flood khó truy vết."],
         "Mục 7.3 báo cáo"),
        ("C9", 2, "Sao không dùng lọc IP giả mạo ở router (ingress/egress filtering, BCP 38)?",
         "Lọc như vậy nên có và bổ sung cho NR: nó chặn gói giả mạo đi ra khỏi mạng. Nhưng lọc chỉ chặn gói, không cho biết thiết bị nào "
         "đã bị nhiễm; NR chỉ ra đúng thiết bị đang phát flood để kích hoạt MTD hoặc cách ly. Ngoài ra nhiều mạng IoT gia đình không cấu hình lọc.",
         [],
         ""),
        ("C10", 2, "V4 là gì và vì sao thất bại? Sao bảng ghi V4 0,620 mà tiêu chí ghi 0,717?",
         "V4 là bản rút gọn của KitNET: chia 115 đặc trưng thành các nhóm tương quan không quá 10 đặc trưng, mỗi nhóm một AE nhỏ, "
         "thêm một AE ở tầng đầu ra; trung vị 2.222 tham số, khoảng 28% của V1. CK-RQ4 so bản fp32 với fp32: V4 0,717 với V1 0,689, "
         "p = 0,63, không có ý nghĩa. Bản int8 thì V4 chỉ 0,620, kém V1 int8 0,717. Recall tcp/udp của V4 vẫn chỉ 0,44 đến 0,56: "
         "đổi kiến trúc không sửa được, vì thiếu tín hiệu chứ không phải thiếu model.",
         ["Số tham số V4 thay đổi theo thiết bị (2.120–2.371) vì số nhóm đặc trưng khác nhau.",
          "Một giải thích khả dĩ cho việc int8 làm V4 tụt mạnh: nhiều AE nhỏ, mỗi AE chịu sai số lượng tử riêng, rồi cộng dồn ở tầng đầu ra.",
          "V4 int8 chậm hơn nhiều: p95 476 µs, so với 7 µs của V1 int8."],
         "Mục 3.3, Bảng 4"),
        ("C11", 3, "V3 có hơn Isolation Forest một cách có ý nghĩa thống kê không?",
         "Không ạ. Trung bình V3 0,997 so với IF 0,886, nhưng theo từng thiết bị V3 thắng 4, thua 4 và hòa 1; các thiết bị thua đều chênh "
         "dưới 0,015 vì V3 đã gần 1. Kiểm định hai phía cho p = 1,0. CK-RQ2 chỉ yêu cầu V3 đạt ít nhất mức của IF là 0,886, "
         "không yêu cầu hơn IF có ý nghĩa.",
         ["Khoảng cách trung bình lớn đến từ vài thiết bị mà IF cũng bỏ sót flood (recall tcp/udp của IF trung bình 0,78)."],
         "Bảng 7 báo cáo"),
        ("C12", 2, "Sao V1 int8 (0,717) lại cao hơn V1 fp32 (0,689)?",
         "Sau khi lượng tử hóa, em hiệu chỉnh lại ngưỡng trên tập opt nên tr* và ws* hơi khác, bắt thêm được một ít tcp/udp: recall 0,489 so với 0,422. "
         "Nhưng chênh lệch nằm trong khoảng tin cậy (±0,08), nên em không kết luận int8 tốt hơn.",
         [],
         "Bảng 4 báo cáo"),
        ("C13", 2, "Sao recall tcp của V1 theo thiết bị toàn số tròn 0,8, 0,2, 0,0?",
         "Vì cả đoạn flood chỉ có khoảng 100 vector khác nhau lặp lại, nên với mỗi seed, model hoặc bắt gần hết hoặc bỏ gần hết. "
         "Trung bình 5 seed nên ra bội số của 0,2; ví dụ 0,8 là 4/5 seed bắt được. Điều đó cho thấy AE rất không ổn định với loại tấn công này, "
         "còn V3 đạt 1,00 ở mọi seed.",
         [],
         "Slide 14, Bảng 5"),
        ("C14", 1, "Chi phí trên edge thế nào? Nói NR thêm 0,6 µs mà V3 đầy đủ lại 49,8 µs?",
         "NR chỉ thêm 0,60 µs vào p95 mỗi gói (7,01 lên 7,61 µs) và 124 byte trạng thái; gói V3 lớn nhất 22,9 KB. "
         "Con số 49,8 µs là cả đường đi của V3 gồm lượng tử hóa, MSE, so ngưỡng và NR, chủ yếu tốn do gọi numpy cho mảng nhỏ; "
         "vẫn được khoảng 20 nghìn mẫu mỗi giây trên 1 lõi. Đo bằng Python; viết bằng C thì NR chỉ vài nano-giây.",
         ["Profile edge: 1 luồng, ghim 1 E-core của i7-13650HX, batch 1; không phải Raspberry Pi thật.",
          "Tiêu chí CK-RQ3: p95 tăng ≤ 1 µs, trạng thái ≤ 1 KB, gói ≤ 50 KB → đạt."],
         "Slide 6, Bảng 9"),
    ]),
    ("D. CK2 – MTD lai vòng kín trên mạng giả lập", [
        ("D1", 1, "Mạng giả lập dựng thế nào? Có phải mạng thật không?",
         "Không phải mạng thật, mà là mô phỏng sự kiện rời rạc trong bộ nhớ, không gửi gói tin nào ra ngoài. Topology, CVE và ASP lấy đúng "
         "bài báo: 8 VM, lối vào A, mục tiêu V8. Mỗi VM từ V1 đến V7 chạy cổng IoT của một thiết bị N-BaIoT; mỗi bước phát lại 100 gói "
         "test thật, benign khi VM sạch, gói tấn công khi VM đã bị chiếm. Bộ phát hiện trên mỗi VM là bộ phát hiện thật của CK1.",
         ["Mỗi bước, xác suất khai thác thành công một VM = λ·ASP với λ = 0,05; 400 bước mỗi lần chạy; 300 lần Monte Carlo mỗi cấu hình, "
          "cùng chuỗi seed cho mọi chính sách.",
          "MTD sự kiện chỉ kích hoạt khi cảnh báo kéo dài đủ số bước xác nhận (chọn trên benign), cooldown 5 bước; VM bị MTD ngừng phục vụ 2 bước."],
         "Slide 7"),
        ("D2", 1, "ASR và thời gian lộ diện là gì?",
         "ASR là tỉ lệ số lần chạy mà kẻ tấn công chiếm được V8 trong 400 bước, có KTC 95% Wilson. Thời gian lộ diện là tổng số VM-bước "
         "đang bị chiếm trên 100 bước, đo mức hệ thống bị lộ dù kẻ tấn công chưa tới đích.",
         ["Thêm: số MTD trên 100 bước, MTD lãng phí (MTD trên VM sạch), thời gian bot lưu trú, độ trễ phát hiện."],
         "Mục 4.2 báo cáo"),
        ("D3", 1, "Kết quả chính của CK2 là gì?",
         "Với kẻ tấn công né tránh, MTD lai dùng V1 để mất V8 ở 88% số lần chạy, dùng V3 chỉ 0,3%; time-based với cùng số lần MTD mất 100%. "
         "Thời gian lộ diện giảm từ 85,7 xuống 8,9. Nghĩa là lỗ hổng của bộ phát hiện truyền thẳng thành lỗ hổng của MTD vòng kín, "
         "và vá bộ phát hiện thì vá luôn MTD.",
         ["Kẻ tấn công hỗn hợp: lai V1 T = 60 0,097 so với lai V3 0,000; khoảng cách nhỏ hơn vì V1 bắt tốt 8/10 loại.",
          "Event V1 / V3 (né tránh): 0,890 / 0,000. Bot lưu trú 6,4 → 0,02 bước."],
         "Slide 8, Bảng 11"),
        ("D4", 2, "Vì sao MTD theo thời gian gần như vô dụng?",
         "Luân phiên 7 VM thì mỗi VM chỉ được làm mới một lần sau 7·T bước, trong khi bot chỉ cần khoảng 20 bước để nhảy sang VM kế tiếp: "
         "nhịp luân phiên chậm hơn nhịp lây lan. Chỉ khi T = 1, gần 100 lần MTD trên 100 bước, ASR mới xuống 0,18; từ T = 5 trở lên ASR ≥ 0,99.",
         ["Nhắm VM trung tâm nhất theo Eq. 8 của bài báo (T = 20) cũng không khá hơn: ASR 1,00.",
          "Luân phiên mù còn lãng phí: T = 5 tốn 19,5 MTD/100 bước, trong đó 13,8 trên VM sạch."],
         "Mục 4.4 báo cáo"),
        ("D5", 2, "So sánh \"cùng ngân sách MTD\" nghĩa là gì, tính thế nào?",
         "Mỗi chính sách thực hiện số lần MTD khác nhau, nên để công bằng em so với time-based có cùng số MTD trên 100 bước. "
         "Em chạy time-based với 10 chu kỳ T từ 1 đến 100 để có đường chi phí – an ninh, rồi nội suy tuyến tính ASR theo log số lần MTD.",
         ["Ví dụ lai V3 T = 60 tốn 13,5 MTD/100 bước; time-based cùng ngân sách có ASR 1,00, so với 0,003."],
         "Slide 16, Bảng 12"),
        ("D6", 3, "Kẻ tấn công \"né tránh\" có thực tế không? Sao nó biết điểm mù?",
         "Đây là giả định trường hợp xấu nhất: kẻ tấn công biết điểm yếu của bộ phát hiện, vì điểm yếu đó đã được công bố ngay trong bài giữa kỳ, "
         "nên chỉ dùng flood tcp/udp giả mạo nguồn. Mục đích là kiểm tra điểm mù của bộ phát hiện có truyền sang MTD hay không. "
         "Em cũng chạy kẻ tấn công hỗn hợp chọn ngẫu nhiên trong 10 loại để có kịch bản bình thường.",
         [],
         "Mục 4.2 báo cáo"),
        ("D7", 3, "Sao shuffle một mình gần như vô dụng, trái với bài báo?",
         "Bài báo đánh giá tĩnh bằng chỉ số rủi ro. Trong vòng kín, shuffle chỉ làm bot mất chỗ đứng với xác suất 0,5 và có thể dời VM bị chiếm "
         "tới gần mục tiêu, còn diversity cài lại hệ thống nên xóa hẳn chỗ đứng. Kết quả với kẻ tấn công né tránh: chỉ shuffle 0,923, chỉ diversity 0,000, "
         "kết hợp 0,003. Ngoài ra lần chạy đầu em phát hiện phép shuffle suy ra từ ví dụ của bài báo, khi lặp lại, cắt vĩnh viễn đường tới mục tiêu, "
         "cho ASR = 0 giả; em đổi sang shuffle hoán đổi vị trí giữ nguyên độ khó của đồ thị và ghi rõ trong nhật ký.",
         ["Kiểm tra lỗi: 60/60 lần chạy event V1 bị cắt đường A→V8 sau trung bình 29 bước. Kết quả lần chạy lỗi không được dùng; tiêu chí CK-RQ5 không đổi.",
          "Shuffle mới: VM đổi host và vị trí mạng với một VM ở host khác; đồ thị sau shuffle đẳng cấu với trước (có test kiểm tra)."],
         "Mục 4.2, 4.4 báo cáo"),
        ("D8", 2, "Sao không thử redundancy?",
         "Redundancy nhân bản VM, nó không xóa chỗ đứng của bot đang ở trong VM nên ít ý nghĩa trong vòng kín. Bài báo kết luận tổ hợp tốt nhất là "
         "shuffle + diversity, nên em tập trung so S, D và S+D. Thử redundancy là hướng mở rộng.",
         [],
         ""),
        ("D9", 2, "λ = 0,05 và các hằng số khác lấy từ đâu? Kết quả có phụ thuộc vào chúng không?",
         "Đó là giả định của em, ghi rõ trong EmuConfig: λ = 0,05, ngừng phục vụ 2 bước, cooldown 5, 100 gói mỗi bước. Mọi chính sách dùng cùng giả định, "
         "nên kết quả chỉ dùng để so sánh tương đối giữa các chính sách, không để dự báo thời gian thật. Báo cáo chưa có phân tích độ nhạy theo λ; "
         "bước tiếp theo là chạy trên testbed ảo hóa với gói tin thật.",
         [],
         "Mục 4.2, 7.3 báo cáo"),
        ("D10", 2, "Sao mạng giả lập chỉ dùng 7 thiết bị, thiếu Ennio và Samsung?",
         "Topology của bài báo có 7 VM phục vụ (V1–V7) và V8 là mục tiêu. Em gán 7 VM cho 7 thiết bị có đủ 10 loại tấn công, để kẻ tấn công hỗn hợp "
         "chọn được trong cả Mirai lẫn BASHLITE; Ennio và Samsung chỉ có BASHLITE.",
         ["V6 (SimpleHome 1002) và V7 (SimpleHome 1003) là hai VM mà V1 int8 mù flood tcp/udp (recall 0,00 ở seed 42)."],
         "Bảng 10 báo cáo"),
        ("D11", 1, "So với bài báo chính, đóng góp của CK2 là gì?",
         "Bài báo chỉ có MTD theo thời gian, đánh giá tĩnh và không có bộ phát hiện. Em giữ topology, CVE, ASP của bài và thêm vòng kín: "
         "lưu lượng thật, bộ phát hiện thật kích hoạt MTD sự kiện và lai, kẻ tấn công di chuyển, rồi so sánh ở cùng số lần MTD. "
         "Kết luận \"shuffle + diversity tốt nhất\" của bài không lặp lại được trong vòng kín, vì diversity một mình đã đủ.",
         [],
         "Bảng 19 báo cáo"),
        ("D12", 2, "Báo động giả của NR gây lãng phí MTD bao nhiêu?",
         "Với event V3, mỗi 100 bước có 12,0 lần MTD, trong đó 3,1 lần trên VM sạch; lai V3 T = 60 là 13,5 lần với 4,7 lần lãng phí, "
         "gồm cả phần luân phiên theo thời gian. Số bước xác nhận và cooldown 5 bước giữ cho MTD không bị kích hoạt liên tục.",
         [],
         "Bảng 11 báo cáo"),
    ]),
    ("E. CK3 – học liên kết", [
        ("E1", 1, "Học liên kết được thiết lập thế nào?",
         "9 gateway, mỗi gateway giữ benign của thiết bị mình; scaler và ngưỡng tính tại chỗ, chỉ trọng số AE được gửi lên. "
         "Model là AE kiến trúc Meidan, 36.876 tham số, cùng kiến trúc với B1 huấn luyện tập trung ở giữa kỳ. "
         "Tối đa 40 vòng, mỗi vòng 1 epoch cục bộ, dừng sớm theo val loss của client trung thực. So 3 cách gộp: FedAvg, median, trimmed-mean.",
         ["3 cách gộp × 3 kịch bản (không tấn công, đầu độc dữ liệu, khuếch đại ×9) × 5 seed = 45 lần chạy.",
          "Client độc hại là PT-737E; macro-F1 báo cáo trên 8 client trung thực để mọi kịch bản so trên cùng tập thiết bị."],
         "Slide 10"),
        ("E2", 1, "Vì sao FedAvg kém huấn luyện tập trung 0,074?",
         "FedAvg đạt 0,701 so với 0,775 khi tập trung. Khoảng cách tập trung ở vài thiết bị có hành vi khác số đông, lớn nhất PT-838 (0,554 so với 0,911). "
         "Dữ liệu giữa các gateway không đồng nhất, tức non-IID: lấy trung bình trọng số kéo model về phía đa số, còn huấn luyện tập trung xáo trộn dữ liệu "
         "nên mỗi batch đã thấy mọi thiết bị.",
         ["Ecobee 0,672 so với 0,782; PT-737E 0,801 so với 0,999."],
         "Bảng 15 báo cáo"),
        ("E3", 2, "Có phải do chạy ít vòng nên FedAvg chưa hội tụ?",
         "Em đã hậu kiểm: cho FedAvg chạy tới 120 vòng trên 2 seed, model tự dừng ở vòng 88 và 76, nhưng macro-F1 của 8 client trung thực không đổi, vẫn 0,661. "
         "Vậy khoảng cách chủ yếu do dữ liệu non-IID, không phải do số vòng. Phần này thêm sau khi thấy kết quả nên không dùng để chấm tiêu chí.",
         [],
         "Mục 5.4 báo cáo"),
        ("E4", 3, "Bị khuếch đại ×9 mà macro-F1 của FedAvg lại tăng? Vô lý?",
         "Model FedAvg thực sự bị phá hủy: val loss tăng khoảng 572 nghìn lần. Nhưng ngưỡng tr* và ws* được chọn lại tại mỗi client trên benign, "
         "nên một AE hỏng, có sai số tái tạo xấp xỉ độ lớn vector đặc trưng, biến thành thước đo khoảng cách tới benign. Có seed nó còn bắt được flood tcp/udp "
         "mà AE tốt bỏ sót, có seed thì kém đi: Δ dao động từ −0,144 đến +0,339. Bài học: macro-F1 phía client không phản ánh sức khỏe model, "
         "máy chủ phải giám sát val loss hoặc độ lớn cập nhật.",
         ["FedAvg khi bị khuếch đại dừng sớm sau trung bình 11 vòng. Median và trimmed-mean giữ model lành: val loss chỉ gấp 1,1 lần."],
         "Slide 10, Bảng 13–14"),
        ("E5", 2, "Tấn công khuếch đại ×9 hoạt động thế nào?",
         "Client độc hại nhân cập nhật của mình lên 9 lần và khai man số mẫu bằng tổng của cả mạng, nên trong FedAvg nó chiếm phần lớn trọng số "
         "và kéo model chung về phía nó, kiểu thay thế model của Bagdasaryan 2020. Median và trimmed-mean lấy theo từng tọa độ nên bỏ qua được giá trị cực đoan.",
         [],
         "Mục 5.1 báo cáo"),
        ("E6", 2, "Sao median và trimmed-mean kém FedAvg khi không có tấn công?",
         "Khi không tấn công, median và trimmed-mean đạt 0,658 so với FedAvg 0,688. Với dữ liệu non-IID, cập nhật của client trung thực nhưng khác số đông "
         "bị coi là ngoại lai và bị cắt, chủ yếu ở Samsung (−0,132) và Ecobee (−0,109). Đó là cái giá của gộp bền vững.",
         [],
         "Mục 5.3 báo cáo"),
        ("E7", 2, "Median và trimmed-mean chịu được bao nhiêu client độc hại?",
         "Median theo tọa độ chịu được dưới một nửa số client độc hại, tức tối đa 4/9. Trimmed-mean bỏ 1 giá trị lớn nhất và 1 nhỏ nhất mỗi tọa độ "
         "nên chịu được 1 client độc hại. Em mới thử 1 client độc hại, đây là hạn chế.",
         [],
         ""),
        ("E8", 2, "Sao đầu độc dữ liệu gần như không ảnh hưởng?",
         "Client độc hại trộn mẫu tấn công vào dữ liệu train theo tỉ lệ 1:1, nhưng nó chỉ là 1 trong 9 client nên bị 8 client benign pha loãng: "
         "FedAvg chỉ đổi +0,014, median +0,030. Vì FedAvg không giảm hơn 0,05 như tiêu chí giả định nên CK-RQ6(b) không đạt.",
         [],
         "Bảng 14 báo cáo"),
        ("E9", 2, "Học liên kết có bảo đảm riêng tư không? Truyền 106 MB còn nhiều hơn gom 79 MB dữ liệu?",
         "Dữ liệu mạng thô không rời gateway, nhưng trọng số vẫn có thể làm lộ thông tin; em chưa dùng differential privacy hay mã hóa. "
         "Về băng thông, đúng là với một lần huấn luyện thì FL ở đây tốn hơn: khoảng 106 MB cho 40 vòng so với khoảng 79 MB benign train. "
         "Lợi ích chính là riêng tư, và trong thực tế dữ liệu sinh ra liên tục, còn kích thước model cố định 144 KB mỗi lần gửi.",
         ["Lưu ý thêm nếu thầy hỏi sâu: secure aggregation giấu cập nhật của từng client, nên khó kết hợp trực tiếp với median hay trimmed-mean."],
         "Mục 5.3 báo cáo"),
        ("E10", 2, "Sao chọn PT-737E làm client độc hại?",
         "Em chỉ định cố định một client trước khi chạy để mọi kịch bản so sánh ghép cặp theo seed; về nguyên tắc chọn thiết bị nào cũng được. "
         "Hạn chế là em chưa thử đổi client độc hại hay nhiều client độc hại cùng lúc.",
         [],
         ""),
        ("E11", 2, "Sao Ennio chỉ đạt 0,32 ở mọi cách, kể cả tập trung?",
         "Model học liên kết là AE thuần, chưa ghép NR, mà Ennio, SimpleHome 1002 và 1003 chính là các thiết bị AE bỏ sót flood tcp/udp. "
         "Ở mức cửa sổ, mỗi cửa sổ tấn công bị bỏ sót bị tính là benign sai, nên F1 của lớp benign sụp và kéo macro-F1 xuống. "
         "Với V3 ở CK1, Ennio đạt 0,998. Ghép FL với NR là hướng tiếp theo.",
         [],
         "Bảng 15 báo cáo"),
    ]),
    ("F. Hệ thống demo", [
        ("F1", 1, "Hệ thống gồm những gì?",
         "4 tầng: tầng AI xuất gói V3 cho từng thiết bị; backend FastAPI có NR trong bộ phát hiện, API mô phỏng MTD và API bảng thí nghiệm; "
         "CSDL SQLite lưu cảnh báo và hành động MTD; dashboard HTML/JS vẽ cảnh báo AE và NR, và mô phỏng mạng giả lập từng bước.",
         [],
         "Slide 11"),
        ("F2", 1, "Gói V3 gồm gì, chống bị sửa thế nào?",
         "Mỗi thiết bị có model.tflite (V1 int8), scaler.json và meta.json chứa ngưỡng, danh sách 115 cột, SHA-256 của model và khối NR. "
         "Backend kiểm tra SHA-256 và tính hợp lệ của khối NR khi nạp; gói bị sửa hoặc sai thì bị từ chối.",
         ["Khối NR: chỉ số cột, ngưỡng gốc 1,5, n, k; kiểm tra cột trong [0, 115), n ≥ 1, 1 ≤ k ≤ n."],
         "Mục 6.1 báo cáo"),
        ("F3", 1, "Demo có phải số liệu thật không? Nếu demo lỗi thì sao?",
         "Demo phát lại dữ liệu test thật của N-BaIoT qua backend thật: flood tcp của Ennio có 1.994/2.000 cửa sổ cảnh báo, đều do NR; benign của Ennio 0 cửa sổ. "
         "Nếu server không chạy, em chiếu ảnh dashboard ở Slide 7 và 11, số liệu trong báo cáo giữ nguyên.",
         ["Mô phỏng trong demo: với V1 kẻ tấn công chiếm V8 ở bước 198 dù có 27 lần MTD (24 do cảnh báo); với V3 V8 được giữ suốt 400 bước, 57 lần MTD (50 do cảnh báo)."],
         "Slide 7, 11"),
        ("F4", 1, "Kiểm thử thế nào?",
         "Có 92 test tự động cho phần AI và backend, đều qua. Phần mới kiểm tra NR bắt flood và im lặng với benign, k* đúng định nghĩa, "
         "3 cách gộp FL, mô phỏng MTD (kẻ tấn công né tránh lọt qua V1, shuffle giữ đồ thị đẳng cấu) và backend từ chối khối NR sai.",
         [],
         "Mục 6.4 báo cáo"),
    ]),
    ("G. Hạn chế và hướng phát triển", [
        ("G1", 1, "Sao không chạy trên Raspberry Pi?",
         "Em không có phần cứng nên dùng profile edge giả lập như giữa kỳ: 1 luồng ghim vào 1 lõi E-core. Trên ARM sẽ chậm hơn nhiều lần, "
         "nhưng biên an toàn lớn, khoảng 20 nghìn mẫu mỗi giây. Em cũng chưa đo phần trích đặc trưng AfterImage, phần tốn nhất trên gateway thật.",
         [],
         "Mục 7.3 báo cáo"),
        ("G2", 2, "N-BaIoT từ 2018, có còn đại diện cho botnet hiện nay không?",
         "Đây là hạn chế: N-BaIoT chỉ có Mirai và BASHLITE. Em giữ cùng bộ dữ liệu để so sánh được với bài giữa kỳ; thêm bộ dữ liệu mới nằm ngoài phạm vi. "
         "Nguyên lý của NR áp dụng được ở bất kỳ đâu kẻ tấn công giả mạo nguồn, nhưng em chưa kiểm chứng trên bộ dữ liệu khác.",
         [],
         ""),
        ("G3", 1, "Hướng phát triển tiếp theo?",
         "Đo trên ARM thật, cả phần trích đặc trưng; chọn k* trên nhiều đoạn benign hoặc cập nhật trực tuyến để giảm FPR; thêm tín hiệu tốc độ khác như số cổng, "
         "kích thước gói; chạy MTD trên testbed ảo hóa với gói tin thật; thêm differential privacy và giám sát val loss cho học liên kết.",
         [],
         "Slide 13"),
        ("G4", 2, "Triển khai thực tế ở đâu?",
         "Đặt ở gateway IoT hoặc router gia đình: mỗi thiết bị một AE int8 kèm NR. Cảnh báo kích hoạt MTD trong hạ tầng IoT ảo hóa như bài báo, "
         "hoặc cách ly thiết bị. Học liên kết dùng giữa các gateway của một tổ chức hay nhà mạng mà không gom dữ liệu thô.",
         [],
         ""),
        ("G5", 1, "Bài có vấn đề an toàn, đạo đức nào không?",
         "Em chỉ dùng dữ liệu công khai N-BaIoT trên máy cá nhân, không chạy mã độc, không quét hay tấn công hệ thống thật. "
         "Kẻ tấn công trong CK2 và client độc hại trong CK3 chỉ là mô phỏng trong bộ nhớ; hành động MTD của backend chỉ ghi vào CSDL.",
         [],
         "Mục 7.4 báo cáo"),
    ]),
]

TOP = ["A1", "A3", "C1", "C2", "C5", "C8", "D3", "D7", "E4", "G1"]
TIPS = [
    "Nói phần **Trả lời** trước (15–30 giây); chỉ đưa phần \"Nếu hỏi thêm\" khi thầy hỏi tiếp.",
    "Mỗi câu trả lời kèm ít nhất một con số cụ thể và chỉ vào slide hoặc bảng tương ứng.",
    "Tiêu chí không đạt thì nói rõ \"không đạt\" và nêu nguyên nhân; không nói \"gần đạt\".",
    "Chưa thử thì nói \"em chưa thử, đó là hạn chế\" và nêu cách sẽ làm; không đoán số liệu.",
    "Slide phụ lục 14–18 có bảng theo thiết bị, ablation n, so sánh cùng ngân sách MTD và CK3 đầy đủ: mở ra khi bị hỏi sâu.",
]


def all_q():
    return {c: (lvl, q) for _, qs in SECTIONS for c, lvl, q, *_ in qs}


def build_md() -> int:
    idx = all_q()
    L = ["# HỎI – ĐÁP DỰ KIẾN KHI BẢO VỆ BÀI CUỐI KỲ – DT043-CK", "",
         "Hoàng Thanh Trà – MSSV 1150080120 – Lớp 11_ĐHCNPM_2. Số liệu khớp báo cáo cuối kỳ và `src/results/tables/`.", "",
         "Mức độ: " + " · ".join(STAR.values()) + ".", "", "## Cách trả lời", ""]
    L += [f"- {t}" for t in TIPS]
    L += ["", "## 10 câu dễ bị hỏi nhất", ""]
    L += [f"{i}. **{c}** – {idx[c][1]}" for i, c in enumerate(TOP, 1)]
    n = 0
    for title, qs in SECTIONS:
        L += ["", f"## {title}"]
        for code, lvl, q, short, more, ref in qs:
            n += 1
            L += ["", f"### {code}. {q}", "", f"*{STAR[lvl]}*" + (f" · Chỉ vào: {ref}" if ref else ""), "",
                  f"**Trả lời:** {short}"]
            if more:
                L += ["", "Nếu hỏi thêm:"] + [f"- {m}" for m in more]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("đã ghi", OUT_MD)
    return n


def build_docx() -> None:
    from docx_helpers import Report
    idx = all_q()
    R = Report()
    R.para("HỎI – ĐÁP DỰ KIẾN KHI BẢO VỆ BÀI CUỐI KỲ", bold=True, size=16, align="center")
    R.para("Đề tài DT043 – Phát hiện botnet IoT tại edge và MTD lai vòng kín", italic=True, align="center")
    R.para("Người trình bày: **Hoàng Thanh Trà** – MSSV 1150080120 – Lớp 11_ĐHCNPM_2", align="center")
    R.para("Mỗi câu gồm phần **trả lời** để nói trong 15–30 giây và phần chi tiết khi thầy hỏi thêm. Mức độ: "
           + " · ".join(STAR.values()) + ". Số liệu khớp báo cáo cuối kỳ và src/results/tables/.", justify=False)
    R.h1("Cách trả lời")
    R.bullets(TIPS)
    R.h1("10 câu dễ bị hỏi nhất")
    R.numbered([f"**{c}** – {idx[c][1]}" for c in TOP])
    for title, qs in SECTIONS:
        R.h1(title)
        for code, lvl, q, short, more, ref in qs:
            R.h2(f"{code}. {q}")
            R.para(STAR[lvl] + (f" · Chỉ vào: {ref}" if ref else ""), italic=True, size=11, justify=False)
            R.para(f"**Trả lời:** {short}")
            if more:
                R.para("Nếu hỏi thêm:", italic=True)
                R.bullets(more)
    R.save(OUT_DOCX)
    print("đã ghi", OUT_DOCX)


if __name__ == "__main__":
    print(build_md(), "câu hỏi")
    build_docx()
