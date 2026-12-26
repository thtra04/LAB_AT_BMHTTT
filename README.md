# LAB_AT_BMHTTT – An toàn Bảo mật Hệ thống thông tin

Repository lưu trữ các bài thực hành, bài giữa kỳ và bài cuối kỳ của học phần **An toàn Bảo mật Hệ thống thông tin**. Mỗi bài gồm tài liệu hướng dẫn, mã nguồn, bằng chứng thực hiện, kết quả và hướng dẫn chạy lại khi có thể.

| Mục | Nội dung |
|---|---|
| Họ và tên | Hoàng Thanh Trà |
| Mã số sinh viên (MSSV) | 1150080120 |
| Lớp | 11_ĐHCNPM_2 |

## Danh sách bài Lab

| Thư mục | Tên bài Lab |
|---|---|
| [LAB1-9/LAB1](LAB1-9/LAB1/) | Bắt gói tin Telnet – SSH (Examining SSH & Telnet in Wireshark) |
| [LAB1-9/LAB3](LAB1-9/LAB3/) | Nhận diện và ứng phó các mối đe dọa đến an toàn thông tin (Identifying and Responding to Information Security Threats) |
| [LAB1-9/LAB4](LAB1-9/LAB4/) | Khảo sát và đánh giá bề mặt mạng bằng Nmap (Network Attack Surface Assessment with Nmap) |
| [LAB1-9/LAB5](LAB1-9/LAB5/) | Thiết lập mô hình tường lửa pfSense (pfSense Firewall Configuration) |
| [LAB1-9/LAB6](LAB1-9/LAB6/) | Xác thực Active Directory và chính sách truy cập trên pfSense (pfSense AD Authentication & Access Policies) |
| [LAB1-9/LAB7](LAB1-9/LAB7/) | Xây dựng chính sách Web Protection trên mô hình pfSense + Web Proxy (E2Guardian, Squid, ClamAV) |
| [LAB1-9/LAB8](LAB1-9/LAB8/) | Local DNS Attack (DNS Spoofing & Cache Poisoning) |
| [LAB1-9/LAB9/LAB10](LAB1-9/LAB9/LAB10/) | Remote DNS Cache Poisoning – tấn công Kaminsky từ xa (pfSense + Kali, runbook trong `trien_khai/`); video: https://youtu.be/GJx2kGewZlA |
| [LAB10-15/LAB1](LAB10-15/LAB1/) | Mã hóa đối xứng cổ điển – Java Swing + Microsoft SQL Server (LAB 1 phần mật mã); mã nguồn Java + SQL: [ma_nguon](LAB10-15/LAB1/ma_nguon/); video: https://youtu.be/FRcDdw3AoHI |
| [LAB10-15/LAB2](LAB10-15/LAB2/) | Mã hóa đối xứng hiện đại – DES, 3DES, AES, RC4, Twofish, AES-CTR (Java Swing + Microsoft SQL Server, LAB 2 phần mật mã); mã nguồn Java + SQL + Python: [ma_nguon](LAB10-15/LAB2/ma_nguon/); video: https://youtu.be/WcFQV0Bsu-Y |
| [Báo cáo tổng hợp](LAB1-9/11CNPM2-TongHop_Lab1-10_1150080120-HoangThanhTra.docx) | File Word gộp báo cáo các bài trong `LAB1-9/` và phần mật mã, có mục lục |
| [LAB10-15](LAB10-15/) | Các bài mật mã tiếp theo: LAB3 mã hóa khóa công khai, LAB4 Diffie–Hellman + Socket, LAB5 và LAB6 |
| [DT043](DT043/) | Bài giữa kỳ – phát hiện botnet IoT bằng autoencoder nhẹ trên N-BaIoT, huấn luyện theo từng thiết bị, lượng tử hóa int8, benchmark edge, mô phỏng MTD và tái lập có chọn lọc bài báo Masud 2025 |
| [DT043-CK](DT043-CK/) | Bài cuối kỳ – nâng cấp DT043 với CK1 bắt flood TCP/UDP giả mạo nguồn bằng NR/V3, CK2 MTD lai vòng kín trên topology THARM, CK3 học liên kết 9 gateway; có mã nguồn, kết quả, báo cáo, slide, notebook và dashboard demo |

## DT043-CK – quy trình thực hiện và trạng thái

DT043-CK là bài nghiên cứu thực nghiệm kết hợp hai hướng: dùng paper Masud et al. (2025) để tái lập mô hình MTD/THARM và dùng paper Meidan et al. (2018) làm nền tảng cho detector autoencoder trên dữ liệu N-BaIoT. Quy trình gồm:

1. Đọc paper, lập phiếu tái lập, trích xuất dữ liệu, topology, công thức, metric và các điểm hạn chế.
2. Tải và chuẩn bị N-BaIoT: kiểm tra manifest, khử trùng lặp, chia dữ liệu theo thời gian, purge gap, chuẩn hóa per-device và chống leakage.
3. Chạy baseline autoencoder, Isolation Forest, các biến thể nhẹ, lượng tử hóa TensorFlow Lite và benchmark edge.
4. Tái lập THARM của Masud bằng các bảng CVE, OS, dịch vụ, đồ thị tấn công và ba kỹ thuật shuffle, diversity, redundancy; ghi rõ phần khớp và phần không thể tái lập do paper thiếu hoặc mâu thuẫn thông tin.
5. Chạy CK1: phân tích nguyên nhân bỏ sót flood TCP/UDP, thêm bộ đếm độ mới nguồn NR, xây V3, đối chứng V4 KitNET-lite, kiểm định thống kê và xuất gói triển khai.
6. Chạy CK2: phát lại lưu lượng N-BaIoT trên mạng THARM, dùng detector thật để kích hoạt MTD, rồi đo ASR, exposure, chi phí và độ trễ phát hiện bằng Monte Carlo.
7. Chạy CK3: học liên kết trên 9 client, so sánh FedAvg, median và trimmed-mean trong các kịch bản đầu độc dữ liệu.
8. Chạy kiểm thử, đối chiếu tiêu chí đã chốt trước, đóng gói backend/dashboard, báo cáo, slide và hướng dẫn tái lập.

Lệnh chạy lại toàn bộ phần tính toán được đặt trong [DT043-CK/src/run_all.ps1](DT043-CK/src/run_all.ps1). Các kết quả hiện có gồm:

- 92 kiểm thử tự động đạt trong DT043-CK/src/results/pytest_ck.log.
- 3/7 tiêu chí cuối kỳ đạt; các tiêu chí chưa đạt được giữ nguyên và báo cáo trung thực trong [ck_criteria_check.csv](DT043-CK/src/results/tables/ck_criteria_check.csv).
- Báo cáo cuối kỳ: [DOCX](DT043-CK/tailieu/bao_cao/BaoCao_CK_DT043_1150080120_HoangThanhTra.docx) và [PDF](DT043-CK/tailieu/bao_cao/BaoCao_CK_DT043_1150080120_HoangThanhTra.pdf).
- Slide: [PPTX](DT043-CK/tailieu/thuyet_trinh/SlideThuyetTrinh_CK_DT043_1150080120_HoangThanhTra.pptx) và [PDF](DT043-CK/tailieu/thuyet_trinh/SlideThuyetTrinh_CK_DT043_1150080120_HoangThanhTra.pdf).
- Notebook trình bày: [DT043_CK_walkthrough.ipynb](DT043-CK/src/DT043_CK_walkthrough.ipynb).
- Video hiện có trong thư mục tailieu/video/ là video mẫu tham khảo; video demo thật cần được quay riêng trước khi nộp.

### Chạy lại trên Windows

Lệnh chạy đầy đủ:

    cd DT043-CK/src
    py -3.11 -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    $env:PYTHONIOENCODING = "utf-8"
    powershell -ExecutionPolicy Bypass -File run_all.ps1

Nếu chỉ cần kiểm tra nhanh:

    .venv\Scripts\python -m pytest ai/tests backend/tests -q
    .venv\Scripts\python ai/scripts/19_ck_criteria.py

Các script có cơ chế bỏ qua kết quả đã tồn tại. Trước khi nộp DT043-CK cần kiểm tra lại PDF slide sau lần sửa PPTX cuối cùng, quay video demo thật, đọc lại báo cáo và commit/push riêng thư mục bài cuối kỳ.

## Cấu trúc Repository

```
LAB_AT_BMHTTT/
├── README.md
├── LAB1-9/                # các bài Lab 1–9 và LAB10 lồng trong LAB9/
│   ├── 11CNPM2-TongHop_Lab1-10_1150080120-HoangThanhTra.docx   # báo cáo tổng hợp có mục lục
│   ├── LAB1/  LAB3/  LAB4/  LAB5/  LAB6/  LAB7/  LAB8/
│   │   ├── README.md
│   │   └── báo cáo Word, hình, bằng chứng, cấu hình
│   ├── LAB9/
│   │   └── LAB10/         # Remote DNS Cache Poisoning: baocao/, trien_khai/, LAB10_Resources/
├── LAB10-15/              # các bài mật mã LAB1–LAB6
│   ├── LAB1/               # Mã hóa đối xứng cổ điển
│   ├── LAB2/               # Mã hóa đối xứng hiện đại
│   ├── LAB3/               # Mã hóa khóa công khai
│   ├── LAB4/               # Diffie–Hellman + Socket
│   ├── LAB5/               # tài liệu hướng dẫn
│   └── LAB6/               # tài liệu và file bài làm
├── DT043/                 # bài giữa kỳ
│   ├── README.md          # hướng dẫn chạy lại từ đầu
│   ├── src/               # ai/ backend/ db/ frontend/ data/ results/ artifacts/ report/
│   └── tailieu/           # báo cáo, slide, kịch bản, hỏi – đáp và tài liệu paper
└── DT043-CK/              # bài cuối kỳ, nâng cấp từ DT043
    ├── README.md          # hướng dẫn chạy lại và kết quả chính
    ├── src/               # mã nguồn AI, backend, database, frontend, report và kết quả
    │   ├── ai/            # detector, CK1, CK2, CK3, tests và scripts 00–19
    │   ├── artifacts/     # model, scaler, gói triển khai và dữ liệu mô phỏng
    │   ├── results/       # log, bảng, hình và raw results
    │   └── run_all.ps1    # chuỗi lệnh chạy lại toàn bộ
    └── tailieu/           # báo cáo, slide, kịch bản, nhật ký, paper, bản dịch và tiêu chí
```

Mỗi thư mục Lab có file README.md hoặc báo cáo mô tả họ tên, MSSV, tên bài, nội dung thực hiện, kết quả và lưu ý kiểm tra. Dữ liệu thô N-BaIoT không commit vào repository; người dùng tải lại từ nguồn UCI và xác minh bằng manifest. Các mô phỏng MTD, client độc hại và tấn công trong DT043-CK chỉ chạy offline trong bộ nhớ, không quét hoặc tấn công hệ thống thật.
