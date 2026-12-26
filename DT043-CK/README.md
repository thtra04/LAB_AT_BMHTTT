# DT043-CK – Phát hiện botnet IoT tại edge và MTD lai vòng kín (bài cuối kỳ)

| Mục | Nội dung |
|---|---|
| Họ và tên | Hoàng Thanh Trà |
| MSSV | 1150080120 |
| Lớp | 11_ĐHCNPM_2 |
| Học phần | An toàn Bảo mật Hệ thống thông tin – **Bài cuối kỳ** (mã đề DT043, nâng cấp từ bài giữa kỳ [`../DT043`](../DT043)) |
| Dữ liệu | N-BaIoT – UCI, DOI 10.24432/C5RC8J, CC BY 4.0 |
| Paper chính | Masud et al. (2025), *Vulnerability defence using hybrid moving target defence in IoT systems*, Computers & Security 153, 104380 · [PDF](tailieu/docs/b%C3%A1o/Vulnerability%20defence%20using%20hybrid%20moving%20target%20defence%20in%20Internet%20of.pdf) |
| Paper tham chiếu kỹ thuật | Meidan et al. (2018), *N-BaIoT*, IEEE Pervasive Computing · [PDF](tailieu/docs/b%C3%A1o/N-BaIoT%20Network-based%20detection%20of%20IoT%20botnet%20attacks%20using%20deep%20autoencoders.pdf) |
| **Báo cáo cuối kỳ** (có vòng 2, 45 trang) | [Word](tailieu/bao_cao/1150080120_HOANGTHANHTRA_11CNPM2_ANBMHTTT.docx) · [PDF](tailieu/bao_cao/1150080120_HOANGTHANHTRA_11CNPM2_ANBMHTTT.pdf). Bản chỉ có vòng 1: [Word](tailieu/bao_cao/BaoCao_CK_DT043_1150080120_HoangThanhTra.docx) (+ bản PDF cùng tên) |
| **Slide** (có vòng 2; ~5,5 phút, 14 slide + 6 phụ lục) | [pptx](tailieu/thuyet_trinh/SlideThuyetTrinh_CK_DT043_1150080120_HoangThanhTra_vong2.pptx) · [PDF](tailieu/thuyet_trinh/SlideThuyetTrinh_CK_DT043_1150080120_HoangThanhTra_vong2.pdf). Bản chỉ có vòng 1 (~5 phút, 13 slide + 5 phụ lục): [pptx](tailieu/thuyet_trinh/SlideThuyetTrinh_CK_DT043_1150080120_HoangThanhTra.pptx) · [PDF](tailieu/thuyet_trinh/SlideThuyetTrinh_CK_DT043_1150080120_HoangThanhTra.pdf) |
| Kịch bản thuyết trình (có vòng 2; khớp slide `_vong2`, tính 5:33 gồm 72 giây demo) | [.md](tailieu/thuyet_trinh/KICH_BAN_THUYET_TRINH_CK_vong2.md) · [Word](tailieu/thuyet_trinh/KichBanThuyetTrinh_CK_DT043_1150080120_HoangThanhTra_vong2.docx). Bản chỉ có vòng 1 (khớp video mẫu): [.md](tailieu/thuyet_trinh/KICH_BAN_THUYET_TRINH_CK.md) · [Word](tailieu/thuyet_trinh/KichBanThuyetTrinh_CK_DT043_1150080120_HoangThanhTra.docx) |
| Hỏi – đáp dự kiến khi bảo vệ (có vòng 2; 61 câu, có trả lời) | [.md](tailieu/thuyet_trinh/HOI_DAP_CK_vong2.md) · [Word](tailieu/thuyet_trinh/HoiDap_CK_DT043_1150080120_HoangThanhTra_vong2.docx). Bản chỉ có vòng 1 (58 câu): [.md](tailieu/thuyet_trinh/HOI_DAP_CK.md) · [Word](tailieu/thuyet_trinh/HoiDap_CK_DT043_1150080120_HoangThanhTra.docx) – sinh bằng `report/build_hoidap_ck.py` |
| Video mẫu thuyết trình (không commit) | `tailieu/video/Video_mau_thuyet_trinh_CK_DT043.mp4` – slide + demo thật trên dashboard + phụ đề lời thoại |
| Notebook trình bày (đã chạy, có output) | [src/DT043_CK_walkthrough.ipynb](src/DT043_CK_walkthrough.ipynb) |
| Tiêu chí thành công (chốt trước khi chạy) | [tailieu/docs/tieu_chi_thanh_cong_CK.md](tailieu/docs/tieu_chi_thanh_cong_CK.md) |
| Giao thức vòng 2 (chốt trước khi chạy vòng 2) | [tailieu/docs/quy_trinh_vong2.md](tailieu/docs/quy_trinh_vong2.md) |
| Kế hoạch / nhật ký cuối kỳ | [tailieu/KE_HOACH_CK.md](tailieu/KE_HOACH_CK.md) · [tailieu/NHAT_KY_CK.md](tailieu/NHAT_KY_CK.md) |
| Tài liệu giữa kỳ (giữ nguyên) | [tailieu/giua_ky/](tailieu/giua_ky/) – báo cáo, kế hoạch, nhật ký giữa kỳ |

## 0. Nâng cấp gì so với giữa kỳ?

| Lỗ hổng của bài giữa kỳ | Nâng cấp cuối kỳ |
|---|---|
| AE bỏ sót flood **BASHLITE tcp/udp** (recall 0.42–0.47, TPR 0.82) | **CK1** – tìm nguyên nhân gốc (IP nguồn giả mạo → mọi gói đều "nguồn mới"), thêm **bộ đếm độ mới nguồn (NR)** theo tốc độ → **V3 = V1 int8 + NR**; đối chứng **V4 KitNET-lite** |
| MTD chỉ mô phỏng xác suất, không có vòng kín detector → MTD | **CK2** – mạng giả lập đúng topology THARM của bài báo chính, 7 VM phát lại lưu lượng thật, bộ phát hiện thật kích hoạt MTD, kẻ tấn công di chuyển theo đồ thị |
| Huấn luyện tập trung (gom dữ liệu mọi thiết bị) | **CK3** – học liên kết 9 gateway: FedAvg vs median vs trimmed-mean, có client độc hại |
| Demo chỉ có AE | Gói V3 có khối NR, API `/api/emulation`, dashboard vẽ mạng giả lập từng bước |

Không làm: chạy trên Raspberry Pi thật (không có phần cứng – ghi trong mục hạn chế của báo cáo), thêm dataset mới.

## 1. Cấu trúc thư mục

```
DT043-CK/
├── README.md
├── src/                       # MÃ NGUỒN – mọi lệnh chạy tại thư mục này
│   ├── ai/src/nbaiot/         #   thư viện giữa kỳ + novelty.py (NR), kitnet.py (V4), ck_flood.py (CK1), fl.py (CK3), mtd/emulation.py (CK2)
│   │                          #   vòng 2: ck_v2.py (NR đa số, V4 v2), fl_v2.py (FL), npnet.py (AE NumPy), cache_v2.py
│   ├── ai/configs/exp/CK1.yaml, CK1r2.yaml (vòng 2)
│   ├── ai/scripts/            #   00–12 (giữa kỳ) + 13–19 (cuối kỳ) + 22–24 (vòng 2)
│   ├── ai/tests/              #   + test_ck.py, test_npnet.py, test_ck_r2.py
│   ├── backend/               # FastAPI: + NR, /api/emulation, /api/experiments?which=ck1|ck2|ck3|gk, vòng 2: ck1r2|ck2r2|ck3r2  (+ tests/test_api_ck.py)
│   ├── db/, frontend/         # SQLite; dashboard + khung mạng giả lập
│   ├── data/                  # junction → ../DT043/src/data (raw/processed KHÔNG commit) + manifest
│   ├── artifacts/             # models/CK1/, emulation/; vòng 2: models/CK1r2/, emulation_r2/, deploy/ (gói V3 backend đang dùng)
│   ├── results/               # raw/CK1, raw/CK1_edge, raw/CK3, tables/ck*_*.csv, figures/fig_ck*_*.png; vòng 2: raw/CK1r2*, raw/CK3r2, tables/ckr2_*, ck2r2_*
│   ├── report/                # sinh báo cáo, slide, kịch bản, video, notebook cuối kỳ (đầu ra ghi vào ../tailieu/)
│   ├── DT043_CK_walkthrough.ipynb
│   └── run_all.ps1, requirements*.txt
└── tailieu/
    ├── bao_cao/               # báo cáo Word + PDF cuối kỳ
    ├── thuyet_trinh/          # slide, kịch bản
    ├── video/                 # video mẫu (không commit)
    ├── docs/                  # tiêu chí CK, phiếu tái lập, bản dịch, PDF bài báo (báo/)
    ├── giua_ky/               # tài liệu giữa kỳ
    ├── KE_HOACH_CK.md
    └── NHAT_KY_CK.md
```

`src/data`, `src/.venv` và `src/report/node_modules` là **junction** trỏ về `../DT043/src/...` để không nhân đôi ~6 GB. Nếu chỉ có thư mục `DT043-CK`, tạo lại môi trường và tải dữ liệu theo mục 2 (lệnh tự tạo thư mục thật).

## 2. Chạy lại từ đầu (Windows, PowerShell, tại `DT043-CK/src`)

Yêu cầu: Python **3.11**, ~6 GB đĩa, RAM ≥ 16 GB (CK1 3 worker ≈ 2 GB/worker), UnRAR/7-Zip cho dataset; Node.js nếu sinh slide.

```powershell
cd src
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:PYTHONIOENCODING = "utf-8"
powershell -ExecutionPolicy Bypass -File run_all.ps1     # mọi bước dưới đây, bỏ qua phần đã có kết quả
```

| Bước | Lệnh | Thời gian (máy tham chiếu i7-13650HX) |
|---|---|---|
| 1–9. Phần giữa kỳ (dữ liệu, EDA, ma trận, benchmark, MTD, E11/E12) | xem `run_all.ps1`, README giữa kỳ | ~5 giờ nếu chưa có kết quả |
| 13. CK1 – ma trận bắt flood (9 thiết bị × 5 seed, 13 cấu hình) | `.venv\Scripts\python ai/scripts/13_ck1_flood.py --workers 3` | ~1,5–2 giờ |
| 14. CK1 – tổng hợp, kiểm định, hình | `.venv\Scripts\python ai/scripts/14_ck1_aggregate.py` | vài giây |
| 15. CK1 – edge benchmark (máy rảnh) | `.venv\Scripts\python ai/scripts/15_ck1_bench.py` | ~3 phút |
| 8. Xuất gói triển khai V3 | `.venv\Scripts\python ai/scripts/08_export_deploy.py` (bản giữa kỳ: `--exp E4_light`) | vài giây |
| 16. CK2 – MTD lai vòng kín (300 lần/cấu hình) | `.venv\Scripts\python ai/scripts/16_ck2_mtd_emulation.py` | ~10 phút |
| 17. CK3 – học liên kết (45 lần chạy) | `.venv\Scripts\python ai/scripts/17_ck3_fl.py --workers 2` | ~2 giờ |
| 18. CK3 – tổng hợp | `.venv\Scripts\python ai/scripts/18_ck3_aggregate.py` | vài giây |
| 19. Đối chiếu 6 tiêu chí cuối kỳ | `.venv\Scripts\python ai/scripts/19_ck_criteria.py` | vài giây |
| Kiểm thử | `.venv\Scripts\python -m pytest ai/tests backend/tests -q` | ~2 phút |
| 20. Báo cáo Word cuối kỳ (ghi file mới, **không** đụng báo cáo giữa kỳ) | `.venv\Scripts\python report/build_report_ck.py` rồi `powershell -File report/finalize_word.ps1 ..\tailieu\bao_cao\BaoCao_CK_DT043_1150080120_HoangThanhTra.docx` | ~1 phút |
| 21. Slide | `.venv\Scripts\python report/export_deck_ck.py`, `node report/build_deck_ck.js`, `powershell -File report/export_pptx_pdf.ps1 <pptx>` | ~1 phút |
| 22. Kịch bản + video mẫu, notebook | `python report/build_ck_video.py` (Python hệ thống có playwright…), `.venv\Scripts\python report/build_notebook_ck.py` | ~10 phút |

**Vòng 2** (kết quả ghi ra file riêng, không đè vòng 1; chi tiết ở [giao thức](tailieu/docs/quy_trinh_vong2.md)):

| Bước | Lệnh |
|---|---|
| V4 v2 – chọn cấu hình chỉ bằng benign | `.venv\Scripts\python ai/scripts/22_ck_r2_select_v4.py` |
| CK1 – 9 thiết bị × 5 seed | `.venv\Scripts\python ai/scripts/23_ck_r2_run.py ck1 --workers 2` |
| CK3 – mốc tập trung, rồi 45 lần chạy FL | `.venv\Scripts\python ai/scripts/23_ck_r2_run.py central --workers 1`, sau đó `ck3 --workers 3` |
| CK2 – MTD lai với V3 vòng 2 | `.venv\Scripts\python ai/scripts/16_ck2_mtd_emulation.py --ck1 CK1r2` |
| Edge benchmark (máy rảnh) | `.venv\Scripts\python ai/scripts/15_ck1_bench.py --ck1 CK1r2` |
| Xuất gói triển khai V3 vòng 2 | `.venv\Scripts\python ai/scripts/08_export_deploy.py --exp CK1r2` |
| Đối chiếu 7 mục tiêu chí | `.venv\Scripts\python ai/scripts/24_ck_r2_aggregate.py` |
| Kịch bản và hỏi – đáp (lời thoại lấy từ ghi chú của slide `_vong2`) | `python report/build_talk_ck_vong2.py` (Python hệ thống) |
| Ảnh dashboard cho slide và báo cáo `_vong2` (chèn bằng tay) | `python report/capture_dashboard_ck.py --suffix _vong2`, rồi `python report/capture_dashboard_ck.py --suffix _vong2_baocao --width 900` (Python hệ thống có playwright) |

Các script 13, 17 và 23 bỏ qua lần chạy đã có kết quả → dừng/chạy lại bất kỳ lúc nào (13 và 17: `--force` để chạy lại hết; 23: xóa file kết quả của lần cần chạy lại).

## 3. Chạy demo

```powershell
cd src
.venv\Scripts\python -m uvicorn backend.app.main:app --port 8000
```
Mở http://127.0.0.1:8000/ · Swagger http://127.0.0.1:8000/docs · tự chạy mô phỏng: `http://127.0.0.1:8000/?emu=hybrid_V3:evasive` · tự phát lại: `?replay=Ennio_Doorbell:gafgyt/tcp`.

| API mới / thay đổi | Ý nghĩa |
|---|---|
| `POST /api/replay/{device}`, `POST /api/detect` | thêm `n_alarm_ae`, `n_alarm_nr`, `n_fresh`, `nr_n`, `nr_k`, `alarm_reason` (AE / NR / AE+NR), `nr_alarms` |
| `GET /api/emulation?policy=hybrid_V3&attacker=evasive&period=60&technique=SD&seed=7&horizon=400` | một lần chạy mạng giả lập CK2, trả về vết thời gian từng bước |
| `GET /api/experiments?which=ck1\|ck2\|ck3\|gk\|ck1r2\|ck2r2\|ck3r2` | bảng tổng hợp thí nghiệm; đuôi `r2` là vòng 2 |

## 4. Kết quả chính

**CK1 – bắt flood tcp/udp** (9 thiết bị × 5 seed, cùng lưới đánh giá; `results/tables/ck1_summary_by_config.csv`)

| Cấu hình | Tham số | macro-F1 | TPR | FPR | recall gafgyt/tcp · udp |
|---|---|---|---|---|---|
| V1 int8 (giữa kỳ) | 8.059 | 0.7167 | 0.829 | 0.0016 | 0.49 · 0.49 |
| B2 Isolation Forest | – | 0.8857 | 0.928 | 0.0025 | 0.78 · 0.78 |
| V4 KitNET-lite int8 | 2.222 (trung vị; 2.120–2.371) | 0.6199 | 0.713 | 0.0011 | 0.44 · 0.44 |
| **V3 = V1 int8 + NR** | 8.059 + 100 B | **0.9970** | **1.000** | 0.0060 | **1.00 · 1.00** |

- Nguyên nhân gốc: ~99,9 % gói flood tcp/udp có `H_L0.01_weight ≈ 1` (IP nguồn chưa từng thấy – giả mạo), benign test chỉ 0–2,7 %. Mỗi gói riêng lẻ trông hợp lệ, cả chuỗi dài thì không, nên cần đếm theo tốc độ (NR) thay vì chấm từng gói.
- V3 hơn V1 int8 ở 9/9 thiết bị (Wilcoxon p = 0.002). Cái giá: FPR tăng 0.0016 → 0.0060 vì benign test có đoạn nhiều nguồn mới hơn DSopt.
- Ở edge: p95 7.01 → 7.61 µs/mẫu (+0.60 µs), trạng thái NR 124 B, gói V3 lớn nhất 22.9 KB.

**CK2 – MTD lai vòng kín** (topology THARM của Masud 2025, 300 lần Monte Carlo/cấu hình; ASR = tỉ lệ kẻ tấn công chiếm được V8)

| Kẻ tấn công | Không MTD | time-based (cùng số MTD) | event V1 | **event V3** | lai V1 T=60 | **lai V3 T=60** | lộ diện V1 → V3 (VM-bước/100) |
|---|---|---|---|---|---|---|---|
| hỗn hợp (10 loại) | 1.000 | 1.000 | 0.087 | **0.000** | 0.097 | **0.000** | 20.7 → 10.0 |
| né tránh (chỉ tcp/udp giả mạo) | 1.000 | 1.000 | 0.890 | **0.000** | 0.877 | **0.003** | 85.7 → 8.9 |

- V1 mù flood tcp/udp ở V6, V7, nên kẻ tấn công né tránh đi qua các VM đó và MTD vòng kín với V1 gần như vô dụng. Vá bộ phát hiện (NR) thì MTD cũng hết lọt.
- Theo kỹ thuật (lai V3 T=60, né tránh): chỉ shuffle 0.923, chỉ diversity 0.000, shuffle + diversity 0.003. Kết luận "S+D tốt nhất" của bài báo không lặp lại được trong vòng kín, vì diversity đơn lẻ đã đủ.
- Sự cố phương pháp đã sửa: shuffle tổng quát hóa từ ví dụ của bài báo cắt vĩnh viễn đường tới V8 khi lặp lại, cho ASR = 0 giả tạo. Em thay bằng hoán đổi vị trí (đồ thị đẳng cấu). Chi tiết ở `tailieu/NHAT_KY_CK.md` và báo cáo mục 4.2.

**CK3 – học liên kết** (9 gateway, 5 seed, client độc hại PT-737E)

| Gộp | Không tấn công (8 client trung thực) | Δ đầu độc dữ liệu | Δ khuếch đại ×9 | val loss khi khuếch đại |
|---|---|---|---|---|
| FedAvg | 0.6884 | +0.014 | +0.152 (−0.144 … +0.339) | gấp ≈ 570 nghìn lần (model hỏng) |
| Median | 0.6583 | +0.030 | +0.057 | gấp 1.1 lần |
| Trimmed-mean | 0.6583 | +0.030 | +0.030 | gấp 1.1 lần |

- FedAvg (9 thiết bị) đạt 0.7009, so với huấn luyện tập trung cùng kiến trúc 0.7748 (Δ −0.074). Hậu kiểm 76–88 vòng không thu hẹp khoảng cách, nên nguyên nhân là dữ liệu non-IID (PT-838, Ecobee), không phải do chưa hội tụ.
- Khi bị khuếch đại ×9, model FedAvg bị phá hủy nhưng macro-F1 phía client **không giảm**. Lý do: ngưỡng cục bộ biến model hỏng thành thước đo khoảng cách tới benign. Bài học là máy chủ FL phải giám sát val loss hoặc độ lớn cập nhật. Median và trimmed-mean giữ được model lành.

**Đối chiếu tiêu chí chốt trước** (`results/tables/ck_criteria_check.csv`): **đạt 3/7 mục**. Không nới tiêu chí sau khi thấy kết quả.

| Mã | Kết quả | Giá trị đo |
|---|---|---|
| CK-RQ1 | không đạt | recall tcp/udp ≥ 0.95 ở 9/9 thiết bị, nhưng FPR 0.0060 > 0.005 |
| CK-RQ2 | **đạt** | V3 0.9970 > V1, p = 0.002; ≥ 0.886 |
| CK-RQ3 | **đạt** | +0.60 µs p95; 124 B; 22.9 KB |
| CK-RQ4 | không đạt | V4 0.7170 vs V1 0.6889, p = 0.63 |
| CK-RQ5 | **đạt** | lai V3 giảm ASR ~100 % so với time-based cùng số MTD; lộ diện thấp hơn lai V1 ở cả 4 cấu hình |
| CK-RQ6(a) | không đạt | FedAvg 0.7009 vs tập trung 0.7748 |
| CK-RQ6(b) | không đạt | đầu độc dữ liệu không làm FedAvg giảm > 0.05; median Δ 0.030–0.057 |

### Vòng 2 – cải tiến sau khi đã có kết quả vòng 1 (26/12/2026)

Kết quả vòng 2: **đạt 7/7 mục** (`results/tables/ck_criteria_check_r2.csv`). Bảy ngưỡng giữ nguyên. Những gì đã đổi: cách cảnh báo của NR (CK-RQ1), kiến trúc V4 (CK-RQ4), và với CK-RQ6 là đối tượng đo (hệ V3 thay cho AE đơn lẻ) cùng hai kịch bản tấn công. Giao thức chốt trước khi chạy: [tailieu/docs/quy_trinh_vong2.md](tailieu/docs/quy_trinh_vong2.md).

| Mã | Vòng 1 | Vòng 2 | Giá trị đo ở vòng 2 | Thay đổi so với vòng 1 |
|---|---|---|---|---|
| CK-RQ1 | không đạt | **đạt** | recall tcp/udp ≥ 0.95 ở 9/9 thiết bị; FPR 0.0016 | NR cảnh báo khi ≥ 50/100 gói đến từ nguồn mới (vòng 1: 2–7/100) |
| CK-RQ2 | **đạt** | **đạt** | V3 0.9982 > V1, p = 0.002 | như trên |
| CK-RQ3 | **đạt** | **đạt** | +0.41 µs p95; 124 B; 22.9 KB | – |
| CK-RQ4 | không đạt | **đạt** | V4 v2 0.9980 vs V1 0.6889, p = 0.0039; 3.110 tham số | V4 chấm thêm độ hiếm của từng đặc trưng, điểm gói = max theo nhóm |
| CK-RQ5 | **đạt** | **đạt** | ASR lai V3 0.000–0.003 vs time-based 1.000; lộ diện 8.7–9.9 vs lai V1 19.6–85.7 | dùng V3 vòng 2 |
| CK-RQ6(a) | không đạt | **đạt** | FedAvg 0.9981 vs tập trung 0.9989 (Δ −0.0008) | đo hệ V3 tại client thay cho AE đơn lẻ |
| CK-RQ6(b) | không đạt | **đạt** | S1: FedAvg −0.0730, median −0.0002, trimmed-mean −0.0005; S2: FedAvg −0.2968, median +0.0001, trimmed-mean +0.0001 | đo hệ V3; thay hai kịch bản tấn công |

S1 = trộn toàn bộ lưu lượng tấn công vào dữ liệu huấn luyện của client độc hại; S2 = thay model chung để né phát hiện. Số ở CK-RQ6(b) là Δ macro-F1 của 8 client trung thực so với khi không bị tấn công.

| Bộ phát hiện (9 thiết bị × 5 seed) | Tham số | macro-F1 | TPR | FPR | recall gafgyt/tcp · udp |
|---|---|---|---|---|---|
| V1 int8 | 8.059 | 0.7167 | 0.829 | 0.0016 | 0.49 · 0.49 |
| **V3 vòng 2** = V1 int8 + NR (k = 50) | 8.059 + 100 B | 0.9982 | 1.000 | 0.0016 | 1.00 · 1.00 |
| **V4 v2** (không dùng NR) | 3.110 (trung vị, gồm bảng phân vị) | 0.9980 | 1.000 | 0.0076 | 1.00 · 1.00 |

**Cần nói rõ khi trích dẫn vòng 2:**

- Vòng 2 được thiết kế sau khi đã thấy kết quả vòng 1 trên cùng tập test, nên không phải kiểm chứng độc lập. Theo tiêu chí chốt trước, kết quả vẫn là **3/7** (bảng gốc: `results/v1_goc_n100_backup/tables/`).
- Hai kịch bản tấn công của vòng 1 không làm FedAvg giảm (bảng CK3 ở trên), nên CK-RQ6(b) chỉ đạt với hai kịch bản mới S1 và S2. Hai kịch bản này được chọn sau khi chạy thử FedAvg trên chính tập test với seed 998 và 999 (ngoài 5 seed chính thức); median, trimmed-mean và V4 v2 chưa chạy thử trên tập này.
- CK-RQ6 ở vòng 2 đo hệ V3 (AE hoặc NR). NR là luật cục bộ, không học liên kết, nhưng nó bắt hộ tcp/udp mà AE bỏ sót nên làm chênh lệch nhỏ đi. Nếu chỉ đo AE đơn lẻ như vòng 1: (a) đạt, FedAvg 0.7484 vs tập trung 0.7748 (Δ −0.0264); (b) đạt nếu lấy trung bình 5 seed, S1: FedAvg −0.251, median −0.014, trimmed-mean 0.000; S2: FedAvg −0.082, median −0.011, trimmed-mean +0.041. Phần AE đơn lẻ này kém chắc chắn: Δ từng seed của median và trimmed-mean dao động từ −0.082 đến +0.082, rộng hơn chính ngưỡng 0.03, vì tùy seed mà AE bắt được hay bỏ sót tcp/udp.
- FPR của CK-RQ1 là trung bình 9 thiết bị; riêng Samsung là 0.0104.
- NR vòng 2 cảnh báo chậm hơn: độ trễ trung vị của V3 tăng từ 6 lên 53 gói (tcp) và từ 8 lên 56 gói (udp). Kẻ tấn công giữ tỉ lệ gói nguồn mới dưới 50% sẽ lọt qua NR (vòng 1: dưới 2–7%).
- V4 v2 có FPR 0.0076, cao hơn V3 (0.0016); thua V1 ở Danmini (0.9947 so với 0.9977). Bảng độ hiếm của nó có cả `H_L0.01_weight`, đặc trưng mà NR dùng; chưa tách riêng đóng góp của đặc trưng này và của kiến trúc.
- S2 dễ bị máy chủ nhận ra: val loss của client trung thực tăng khoảng 35 nghìn lần. Chưa thử tấn công thích nghi nhắm vào median và trimmed-mean.

Hệ thống: 111 test tự động (AI + backend) đều qua (`results/pytest_ck_r2.log`).

## 5. Phần sinh viên tự làm trước khi nộp

- [ ] Quay **video demo thật** (dashboard + slide) theo kịch bản; video mẫu chỉ để tham khảo nhịp độ.
- [ ] Đọc lại báo cáo Word, cập nhật mục lục (đã cập nhật tự động bằng `finalize_word.ps1`).
- [ ] Commit và push thư mục `DT043-CK/` lên GitHub.

## 6. An toàn và đạo đức

Chỉ dùng dữ liệu công khai N-BaIoT trên máy cá nhân. Không chạy mã độc, không quét/tấn công hệ thống thật. "Kẻ tấn công" của CK2 và "client độc hại" của CK3 chỉ là mô phỏng trong bộ nhớ; hành động MTD của backend chỉ ghi vào CSDL. Không commit dữ liệu thô (`.gitignore`); người dùng tự tải lại từ UCI và kiểm tra bằng manifest.
