# LAB_AT_BMHTTT – An toàn Bảo mật Hệ thống thông tin

Repository lưu trữ các bài thực hành của học phần **An toàn Bảo mật Hệ thống thông tin**.

| Mục | Nội dung |
|---|---|
| Họ và tên | Hoàng Thanh Trà |
| Mã số sinh viên (MSSV) | 1150080120 |
| Lớp | 11_ĐHCNPM_2 |

## Danh sách bài Lab

| Thư mục | Tên bài Lab |
|---|---|
| [LAB1-10/LAB1](LAB1-10/LAB1/) | Bắt gói tin Telnet – SSH (Examining SSH & Telnet in Wireshark) |
| [LAB1-10/LAB3](LAB1-10/LAB3/) | Nhận diện và ứng phó các mối đe dọa đến an toàn thông tin (Identifying and Responding to Information Security Threats) |
| [LAB1-10/LAB4](LAB1-10/LAB4/) | Khảo sát và đánh giá bề mặt mạng bằng Nmap (Network Attack Surface Assessment with Nmap) |
| [LAB1-10/LAB5](LAB1-10/LAB5/) | Thiết lập mô hình tường lửa pfSense (pfSense Firewall Configuration) |
| [LAB1-10/LAB6](LAB1-10/LAB6/) | Xác thực Active Directory và chính sách truy cập trên pfSense (pfSense AD Authentication & Access Policies) |
| [LAB1-10/LAB7](LAB1-10/LAB7/) | Xây dựng chính sách Web Protection trên mô hình pfSense + Web Proxy (E2Guardian, Squid, ClamAV) |
| [LAB1-10/LAB8](LAB1-10/LAB8/) | Local DNS Attack (DNS Spoofing & Cache Poisoning) |
| [LAB1-10/LAB9/LAB10](LAB1-10/LAB9/LAB10/) | Remote DNS Cache Poisoning – tấn công Kaminsky từ xa (pfSense + Kali, runbook trong `trien_khai/`); video: https://youtu.be/GJx2kGewZlA |
| [LAB1-10/LAB10/LAB1](LAB1-10/LAB10/LAB1/) | Mã hóa đối xứng cổ điển – Java Swing + Microsoft SQL Server (LAB 1 phần mật mã); mã nguồn Java + SQL: [ma_nguon](LAB1-10/LAB10/LAB1/ma_nguon/); video: https://youtu.be/FRcDdw3AoHI |
| [LAB1-10/LAB11/LAB2](LAB1-10/LAB11/LAB2/) | Mã hóa đối xứng hiện đại – DES, 3DES, AES, RC4, Twofish, AES-CTR (Java Swing + Microsoft SQL Server, LAB 2 phần mật mã); mã nguồn Java + SQL + Python: [ma_nguon](LAB1-10/LAB11/LAB2/ma_nguon/); video: https://youtu.be/WcFQV0Bsu-Y |
| [Báo cáo tổng hợp](LAB1-10/11CNPM2-TongHop_Lab1-10_1150080120-HoangThanhTra.docx) | File Word gộp báo cáo các bài trong `LAB1-10/`, trình bày theo mẫu `LAB10_MauBaoCao.docx`, có mục lục |
| [LAB11-15](LAB11-15/) | Các bài mật mã tiếp theo (Java Swing + Microsoft SQL Server): LAB3 Mã hóa khóa công khai, LAB4 Diffie-Hellman + Socket; LAB5 (mới có đề bài `LAB5_HuongDan.pdf`) |
| [DT043](DT043/) | Bài giữa kỳ – Phát hiện botnet IoT bằng autoencoder nhẹ (N-BaIoT, per-device AE, lượng tử hóa int8, edge benchmark, MTD lai, tái lập bài báo Masud 2025; hệ thống AI / BE / DB / FE) |
| [DT043-CK](DT043-CK/) | Bài cuối kỳ – nâng cấp DT043: bắt flood tcp/udp giả mạo nguồn (bộ đếm độ mới nguồn NR → V3), MTD lai vòng kín trên mạng giả lập theo topology Masud 2025, học liên kết 9 gateway chống đầu độc; báo cáo, slide, notebook, video mẫu |

## Cấu trúc Repository

```
LAB_AT_BMHTTT/
├── README.md
├── LAB1-10/               # các bài Lab 1–10
│   ├── 11CNPM2-TongHop_Lab1-10_1150080120-HoangThanhTra.docx   # báo cáo tổng hợp có mục lục
│   ├── LAB1/  LAB3/  LAB4/  LAB5/  LAB6/  LAB7/  LAB8/
│   │   ├── README.md
│   │   └── báo cáo Word, hình, bằng chứng, cấu hình
│   ├── LAB9/
│   │   └── LAB10/         # Remote DNS Cache Poisoning: baocao/, trien_khai/, LAB10_Resources/
│   ├── LAB10/
│   │   └── LAB1/          # Mã hóa đối xứng cổ điển (Java Swing + SQL Server): ma_nguon/, anh_baocao/
│   └── LAB11/
│       └── LAB2/          # Mã hóa đối xứng hiện đại (Java Swing + SQL Server): ma_nguon/, anh_baocao/
├── LAB11-15/              # bài mật mã LAB3/ LAB4/ (báo cáo Word, hướng dẫn PDF, anh_baocao/), LAB5/ (đề bài)
├── DT043/                 # bài giữa kỳ
│   ├── README.md          # hướng dẫn chạy lại từ đầu
│   ├── src/               # mã nguồn: ai/ backend/ db/ frontend/ data/ results/ artifacts/ report/
│   └── tailieu/           # báo cáo, slide, kịch bản, hỏi – đáp, docs/ (bài báo, bản dịch, tái lập)
└── DT043-CK/              # bài cuối kỳ (nâng cấp từ DT043)
    ├── README.md          # hướng dẫn chạy lại + kết quả chính
    ├── src/               # mã nguồn giữa kỳ + CK1/CK2/CK3 (data, .venv là junction về DT043/src)
    └── tailieu/           # báo cáo + slide cuối kỳ, kịch bản, nhật ký, giua_ky/ (bản giữa kỳ giữ nguyên)
```

Mỗi thư mục Lab có file `README.md` (hoặc báo cáo) mô tả: họ tên, MSSV, tên bài Lab, nội dung đã thực hiện, kết quả và các lưu ý để giảng viên kiểm tra hoặc chạy lại bài làm. Video quay màn hình không đưa lên repository vì dung lượng lớn.
