# NHẬT KÝ THỰC HIỆN – PHẦN CUỐI KỲ (DT043-CK)

Ghi các bước theo thứ tự thời gian, kèm lệnh, kết quả và sự cố. Kế hoạch: [KE_HOACH_CK.md](KE_HOACH_CK.md). Nhật ký giữa kỳ: [giua_ky/NHAT_KY_GiuaKy.md](giua_ky/NHAT_KY_GiuaKy.md).
Mọi lệnh chạy tại `DT043-CK/src` với `$env:PYTHONIOENCODING = "utf-8"`.

---

## Bước 1 – Dựng thư mục cuối kỳ (07/12/2026)

- Sao chép `DT043/src` → `DT043-CK/src` (robocopy, bỏ dữ liệu và `.venv`). Dữ liệu (`data/raw`, `data/processed`), `.venv` và `report/node_modules` nối bằng **junction** về `DT043/src` để không nhân đôi ~6 GB; `DOWNLOAD_INFO.json`, `MANIFEST.sha256` được sao chép để kiểm tra checksum.
- Báo cáo, kế hoạch, nhật ký giữa kỳ chuyển vào `tailieu/giua_ky/` (giữ nguyên, không sửa). Tài liệu nền sao chép vào `tailieu/docs/`.
- `.gitignore` gốc thêm các mục của DT043-CK (`src/.venv`, dữ liệu, `results/scores/`, `artifacts/savedmodel_tmp/`, `.tmp/`, `db/*.sqlite3`, `tailieu/video/`).

## Bước 2 – EDA nguyên nhân gốc tcp/udp và chốt tiêu chí (07/12/2026, trước 15:17)

- So sánh từng đặc trưng giữa benign và gafgyt/tcp của Danmini, Ennio, SimpleHome 1003: ~99,9% gói tcp/udp có `H_L0.01_weight` ≈ 1 (IP nguồn chưa từng thấy trong ~100 s – giả mạo nguồn), cả đoạn ~90.000 dòng chỉ ~100 vector khác nhau; benign 0,02–0,11% (3 thiết bị đã xem).
- Chốt [docs/tieu_chi_thanh_cong_CK.md](docs/tieu_chi_thanh_cong_CK.md) lúc 15:17 – **trước** lần chạy CK1 đầu tiên (15:21). SHA-256: `313daa293d12e858f3e8d8d22dc00772e6f59dbc4d5e872045914f6255d5039e`.

## Bước 3 – Mã nguồn CK1 (07/12/2026)

- `ai/src/nbaiot/novelty.py` (cờ nguồn mới, đếm cửa sổ, k*, căn lưới V3, đánh giá), `kitnet.py` (V4 KitNET-lite), `ck_flood.py` (một lần chạy: B0, V1, IF, V4 + int8 + 13 cấu hình + ablation n + độ trễ luồng), `ai/scripts/13_ck1_flood.py`, `14_ck1_aggregate.py`, `15_ck1_bench.py`, cấu hình `ai/configs/exp/CK1.yaml`.
- Kiểm tra tái lập: đánh giá V1 trên lưới giữa kỳ khớp tuyệt đối số liệu giữa kỳ (|Δ| = 0).

**Sự cố:**
1. Danmini seed 42: `RuntimeError: failed to create XNNPACK runtime` khi dựng ensemble V4 int8 (19 nhánh nhỏ). Xử lý: `TFLiteRunner` thử XNNPACK trước, lỗi thì dùng op resolver builtin (`BUILTIN_WITHOUT_DEFAULT_DELEGATES`); benchmark ghi rõ delegate. Chạy lại riêng lần chạy lỗi (script tự bỏ qua lần đã xong).
2. RAM: 3 worker CK1 dùng ~2 GB/worker, còn 2,7–4,3 GB trống → CK2 chờ CK1 xong; CK3 chạy song song 2 worker.

## Bước 4 – Ma trận CK1 (07/12/2026)

```powershell
.venv\Scripts\python ai/scripts/13_ck1_flood.py --workers 3      # 44 lần chạy còn lại, ~2–7 phút/lần
```
- Quan sát giữa chừng (trước khi tổng hợp): V3 có TPR ≈ 1 ở mọi lần chạy, nhưng FPR của NR lên 0,005–0,017 ở Danmini, Ennio, Samsung, SimpleHome 1002 (k* nhỏ, benign test có đợt nhiều nguồn mới dày hơn DSopt). **Không** chỉnh n, k* hay tiêu chí – báo cáo nguyên trạng.

## Bước 5 – Mã nguồn CK2, CK3, backend, dashboard (07/12/2026)

- `ai/src/nbaiot/mtd/emulation.py` + `ai/scripts/16_ck2_mtd_emulation.py`; `ai/src/nbaiot/fl.py` + `17_ck3_fl.py` + `18_ck3_aggregate.py`; `19_ck_criteria.py` (cách đọc chặt hơn cho CK-RQ3/5/6 ghi trong docstring, chốt trước khi chạy CK2/CK3).
- Backend: NR trong `detector.py`, API `/api/emulation`, `/api/experiments?which=`; frontend: biểu đồ AE/NR, khung mạng giả lập. Test: `ai/tests/test_ck.py`, `backend/tests/test_api_ck.py`.
- `run_all.ps1` thêm các bước CK1 → CK3 → đối chiếu tiêu chí.

**Sự cố:**
3. **Lỗi FL không học:** 2 lần chạy CK3 đầu tiên cho FedAvg và Median **giống hệt nhau** (macro-F1 0,8476, dừng sau 7 vòng). Nguyên nhân: để "làm mới" Adam cho mỗi client, mã gán 0 cho mọi `optimizer.variables` – nhưng trong Keras 3 danh sách này chứa cả `learning_rate` → lr = 0, model đứng yên ở trọng số khởi tạo. Phát hiện nhờ kết quả trùng khớp đáng ngờ giữa hai cách gộp. Sửa: `optimizer_resetter()` chụp trạng thái ban đầu của optimizer (iteration 0, moment 0, **giữ lr**) và khôi phục; thêm test hồi quy `test_optimizer_reset_keeps_learning_rate_and_model_learns`. Chạy lại toàn bộ CK3 với `--force`.

```powershell
.venv\Scripts\python ai/scripts/17_ck3_fl.py --workers 2 --force
```
- 16:58: dừng CK3 (11/45 lần chạy xong, đều là lần chạy mới sau khi sửa lỗi lr) và chạy tiếp **không** `--force` với 4 worker để tận dụng RAM vừa giải phóng khi CK1 xong (các lần chạy đã có kết quả được bỏ qua):

```powershell
.venv\Scripts\python ai/scripts/17_ck3_fl.py --workers 4
```

## Bước 6 – CK1 xong, CK2 lần chạy đầu phát hiện lỗi mô hình shuffle (07/12/2026)

- CK1: 45/45 lần chạy (lần Danmini seed 42 lỗi XNNPACK được chạy lại riêng: `13_ck1_flood.py --devices Danmini_Doorbell --seeds 42 --workers 1`). Tái lập V1 giữa kỳ: 45/45 trùng tuyệt đối.
- **Sự cố 4 – CK2 crash** (`ValueError: high <= 0`): `apply_mtd` chọn host đích trong các host *đang có VM*; host trống biến mất vĩnh viễn → sau nhiều shuffle mọi VM dồn về một host, danh sách đích rỗng.
- **Sự cố 5 – artifact cắt đồ thị:** sau khi cho phép host trống làm đích, kết quả đầu tiên cho ASR = 0 với mọi chính sách sự kiện, giống hệt nhau giữa kẻ tấn công hỗn hợp và né tránh – đáng ngờ. Kiểm tra hợp lý (đếm số lần chạy mà A không còn đường tới V8): 60/60 lần chạy `event V1` và 58/60 `time T=5` bị **cắt vĩnh viễn A→V8** sau ~7–29 bước, vì `tharm.shuffle` (tổng quát hóa ví dụ mục 4.2 của bài báo, đúng cho 1 bước tĩnh) cho VM chuyển đến host trống không có cạnh vào nào. ASR = 0 khi đó là do mô hình, không phải do bộ phát hiện. Thử ngữ nghĩa "host = phân đoạn mạng" (cạnh vào theo topology gốc) thì ngược lại tạo **đường tắt** (VM kề V8 chuyển lên host H1 nhận cạnh từ A) → time-based ASR = 1. Cả hai đều là artifact.
- **Sửa:** mạng giả lập dùng `tharm.swap_positions` – shuffle = **hoán đổi vị trí** với một VM ở host khác (đồ thị sau đổi đẳng cấu với trước: không tạo đường tắt, không cắt). VM đối tác cũng bị di trú nên chịu cùng xác suất mất chỗ đứng 0,5 và downtime. `tharm.shuffle` giữ nguyên cho phân tích tĩnh của giữa kỳ. Test: `test_swap_positions_keeps_graph_isomorphic_and_swaps_hosts`, `test_shuffle_only_long_run_keeps_physical_hosts`. Sau khi sửa: 0/60 lần chạy bị cắt A→V8.
- Tiêu chí CK-RQ5 **không đổi**; kết quả CK2 báo cáo là kết quả của lần chạy sau khi sửa mô hình. Kết quả của lần chạy lỗi không dùng.

## Bước 7 – CK2 chạy lại sau khi sửa mô hình, hậu kiểm CK3 (07/12/2026)

```powershell
.venv\Scripts\python ai/scripts/16_ck2_mtd_emulation.py --workers 4     # 42 cấu hình × 300 lần chạy, ~6 phút
.venv\Scripts\python ai/scripts/08_export_deploy.py                      # 9 gói V3, mỗi gói 15,7 KB
python report/capture_dashboard_ck.py                                     # ảnh dashboard cho báo cáo/slide
```
- CK2 (né tránh): không MTD ASR 1,00; time-based T ≥ 5 vẫn 1,00; lai V1 T=60 0,88; lai V3 T=60 0,003; time-based cùng số MTD 1,00 → CK-RQ5 đạt ở cả 4 cấu hình (exposure V3 8,7–10,0 so với V1 19,6–85,7). Chỉ shuffle 0,92, chỉ diversity 0,00 → "S+D tốt nhất" của bài báo không lặp lại trong vòng kín.
- Ảnh dashboard: vết lai V1 seed 7 cho thấy shuffle đưa các VM mà V1 mù (SimpleHome 1002/1003) lên đường A→V7→V6→V8.
- CK3 – phát hiện: với khuếch đại ×9, val loss tốt nhất của FedAvg tăng ~5,7·10⁵ lần (trung vị theo seed; model hỏng) nhưng macro-F1 phía client dao động theo seed (có seed tăng, có seed giảm) vì ngưỡng cục bộ biến model hỏng thành thước đo khoảng cách → thêm cột `best_val_median` (chỉ báo sức khỏe model) vào `ck3_summary.csv`; tiêu chí CK-RQ6(b) giữ nguyên.
- **Hậu kiểm (post-hoc, thêm sau khi thấy kết quả, không dùng cho tiêu chí):** FedAvg không tấn công tối đa 120 vòng, seed 42 và 1337 → dừng sớm ở vòng 88 và 76, macro-F1 không đổi (0,661) → khoảng cách với tập trung không do thiếu vòng mà do dữ liệu non-IID. Thêm `--out` cho `17_ck3_fl.py` để không ghi đè kết quả chính:

```powershell
.venv\Scripts\python ai/scripts/17_ck3_fl.py --aggs fedavg --attacks none --seeds 42 1337 --rounds 120 --out CK3_posthoc --workers 2
```

## Bước 8 – Đo edge trên máy rảnh, đối chiếu tiêu chí, sinh tài liệu (07/12/2026)

```powershell
.venv\Scripts\python ai/scripts/15_ck1_bench.py          # máy rảnh, 2 lần lặp
.venv\Scripts\python ai/scripts/14_ck1_aggregate.py
.venv\Scripts\python ai/scripts/18_ck3_aggregate.py
.venv\Scripts\python ai/scripts/19_ck_criteria.py
.venv\Scripts\python -m pytest ai/tests backend/tests -q   # 92 passed
```
- Edge (1 luồng, 1 E-core): p95 V1 7,01 µs → V1+NR 7,61 µs (+0,60 µs/mẫu); trạng thái NR 124 B; gói V3 lớn nhất 22,9 KB → CK-RQ3 đạt.
- **Đối chiếu tiêu chí chốt trước: đạt 3/7** (CK-RQ2, CK-RQ3, CK-RQ5). Không đạt: CK-RQ1 (recall tcp/udp 9/9 thiết bị nhưng FPR 0,0060 > 0,005), CK-RQ4 (V4 0,717 vs V1 0,689, p = 0,63), CK-RQ6(a) (FedAvg 0,701 vs tập trung 0,775), CK-RQ6(b). Không chỉnh tiêu chí.
- Sửa trình bày (không đổi số liệu): bảng tổng hợp CK1 trước đây lấy số tham số V4 của thiết bị đầu tiên (2.371); V4 có số nhóm đặc trưng khác nhau theo thiết bị (2.120–2.371) nên đổi sang **trung vị 2.222** – giống cách tính của CK-RQ4. Mục 5.4 ghi đúng giới hạn 120 vòng của lần hậu kiểm.
- Sinh tài liệu:

```powershell
.venv\Scripts\python report/export_deck_ck.py; node report/build_deck_ck.js
powershell -File report/export_pptx_pdf.ps1 ..\tailieu\thuyet_trinh\SlideThuyetTrinh_CK_DT043_1150080120_HoangThanhTra.pptx   # 18 slide
.venv\Scripts\python report/build_report_ck.py
powershell -File report/finalize_word.ps1 ..\tailieu\bao_cao\BaoCao_CK_DT043_1150080120_HoangThanhTra.docx                      # 26 trang
.venv\Scripts\python report/build_notebook_ck.py           # 13 ô code, 0 lỗi
python report/build_ck_video.py                             # kịch bản .md/.docx + video mẫu (Python hệ thống)
```
- Báo cáo giữa kỳ giữ nguyên trong `tailieu/giua_ky/` (build_report_ck.py từ chối ghi đè file này).

## Bước 9 – Vòng 2: chẩn đoán và chốt giao thức (26/12/2026)

- Vòng 1 đạt 3/7 và được giữ nguyên. Vòng 2 sửa nguyên nhân của các mục không đạt, **không đổi ngưỡng tiêu chí**. Vì thiết kế sau khi đã thấy kết quả vòng 1 trên cùng tập test, vòng 2 không phải một lần kiểm chứng độc lập.
- Giao thức: [docs/quy_trinh_vong2.md](docs/quy_trinh_vong2.md), chốt lúc 18:58, trước khi chạy ma trận chính thức (lần chạy đầu tiên xong lúc 18:59:52). SHA-256: `5469b23bfad51646afc18270d5d40878eaa046ddcf280ccf1990848d4e05ffb2`.
- Nguyên nhân của từng mục:
  - CK-RQ1: k* = 2–7 là số cờ lớn nhất trên DSopt cộng 1, nên benign test chỉ cần dày hơn một chút là báo nhầm.
  - CK-RQ4: sai số tái tạo không đo độ hiếm. Gói flood nằm trong dải giá trị của benign nên AE vẫn tái tạo tốt.
  - CK-RQ6(a): chênh lệch đến từ tcp/udp, tùy seed mà AE bắt được hay bỏ sót.
  - CK-RQ6(b): hai kiểu tấn công của vòng 1 không làm hại được FedAvg nên không có gì để so sánh.
- Chọn V4 v2 trong 9 phương án, chỉ dùng benign DStrn/DSopt, seed 999 (`22_ck_r2_select_v4.py`): "AE + độ hiếm, max" qua 23/27 phép thử với FPR 0,0015; V4 vòng 1 qua 19/27.

## Bước 10 – Mã nguồn vòng 2 (26/12/2026)

- Thư viện: `ck_v2.py` (NR đa số k = n/2, V4 v2), `fl_v2.py` (FL và hai kịch bản tấn công mới), `npnet.py` (AE bằng NumPy, đối chiếu từng bước cập nhật với Keras), `cache_v2.py` (đệm dữ liệu đã chia).
- Script 22–24, cấu hình `ai/configs/exp/CK1r2.yaml`, test `test_npnet.py` và `test_ck_r2.py`. Script 08, 15, 16, 19 nhận thêm lựa chọn CK1r2; hành vi mặc định không đổi.
- Backend chuyển sang bộ phát hiện vòng 2: `artifacts/deploy` xuất lại từ CK1r2, `/api/emulation` đọc `artifacts/emulation_r2`. Lấy lại gói vòng 1 (tại thư mục gốc của repo): `git checkout 560f1bf -- DT043-CK/src/artifacts/deploy`.
- Đối chiếu backend với đánh giá offline trên 4 thiết bị (benign, tcp, udp): 67.153/67.153 vị trí cho cùng quyết định.

**Sự cố:**
6. FL chạy ~21 s/vòng khi bị tấn công S2, bình thường ~3 s. Nguyên nhân là số denormal trong Adam; xả giá trị nhỏ hơn 1e-15 về 0 thì còn 1,5–2,7 s/vòng.
7. `24_ck_r2_aggregate.py` đọc trường `best_val` mà mốc tập trung không có. Phát hiện khi chạy khô trên số ngẫu nhiên và sửa trước khi tổng hợp. Chạy khô thêm 10 tình huống vi phạm: script báo KHÔNG ĐẠT đúng tiêu chí ở cả 10.

## Bước 11 – Chạy chính thức vòng 2 (26/12/2026)

- Lệnh theo bảng "Vòng 2" trong README. Không lượt nào lỗi, mỗi nhóm chỉ dùng một phiên bản mã nguồn:

| Nhóm | Số lượt | Xong lúc | `code_hash` |
|---|---|---|---|
| CK1 | 45/45 | 19:24:54 | `9641702298ad87b3` |
| CK2 | 300 lượt/cấu hình | 19:12:31 | – |
| CK3 – mốc tập trung | 5/5 | 19:28:15 | `03b965615217ad0e` |
| CK3 – FL | 45/45 | 19:39:08 | `6e9c602c65a34462` |

- Seed 123 của CK3 chạy ở tiến trình thứ hai cho nhanh. Tiến trình chính có chạy lặp ba lượt của seed này và ra cùng số trong log.
- Edge đo một lần (19:41:49–19:42:21). Máy không rảnh hoàn toàn: còn một tiến trình CK1 khác chạy nền, CPU tổng 10–26 %.
- Muốn FL tái lập đúng từng bit thì giữ `OPENBLAS_NUM_THREADS=2` (mặc định của script 23). Với 1 luồng, val loss ở kịch bản S1 lệch tới 10 % ngay từ vòng 3.

## Bước 12 – Tổng hợp và kiểm chứng vòng 2 (26/12/2026)

- `24_ck_r2_aggregate.py`: **đạt 7/7**, ngưỡng không đổi (`results/tables/ck_criteria_check_r2.csv`). Giá trị từng mục và các giới hạn: README mục 4. Theo tiêu chí chốt trước, kết quả vẫn là 3/7.
- Vì sao FedAvg giảm (hệ V3, 8 client trung thực, 70 cặp thiết bị–tấn công):
  - S1: 7 cặp có recall dưới 0,95, chủ yếu ở SimpleHome 1002 (mirai/scan 0,986 → 0; gafgyt/scan 1 → 0,014).
  - S2: 26 cặp dưới 0,95; gafgyt/scan bị bỏ sót hoàn toàn ở Philips, PT-838, Samsung và SimpleHome 1002.
  - Median và trimmed-mean: 0 cặp dưới 0,95 ở cả hai kịch bản.
- Kiểm chứng:
  - V1, V1 int8 và V3 với k* cũ trùng vòng 1 ở 45/45 lượt; mốc tập trung trùng kết quả giữa kỳ ở 45/45.
  - Tính lại cả 7 mục bằng mã riêng (CK-RQ5 từ `ck2r2_policies.csv`, các mục khác từ file thô): cùng giá trị.
  - Huấn luyện lại V4 v2 (2 lượt) và FedAvg dưới S2 (seed 42): cùng kết quả.
  - 111 test qua (`results/pytest_ck_r2.log`).
- Chưa cập nhật theo vòng 2: notebook. Báo cáo và slide: bước 13; kịch bản và hỏi – đáp: bước 14; dashboard: bước 15.

## Bước 13 – Cập nhật báo cáo và slide theo vòng 2 (26/12/2026)

- Tệp mới, các bản cũ giữ nguyên:
  - `bao_cao/BaoCao_CK_…_vong2.docx` + PDF, 44 trang, sửa từ `…_ban_cuoi_da_check_AI.docx`. Thêm mục 4.7 (Bảng 4.16–4.19, Hình 4.8) và cập nhật các chỗ liên quan ở tóm tắt, chương 2, 4, 5, 6, 7 và phụ lục.
  - `thuyet_trinh/SlideThuyetTrinh_CK_…_vong2.pptx` + PDF, 20 slide. Thêm slide 13 (vòng 2) và slide 20 (phụ lục F); sửa chữ ở slide 6, 11, 14, 19 và ghi chú ở slide 9, 12, 14. Lời nói dài thêm khoảng 36 giây.
- Hai tệp này sửa trực tiếp, không sinh từ `report/`. Chạy lại `build_report_ck.py` hay `build_deck_ck.js` chỉ ra bản vòng 1.
- `24_ck_r2_aggregate.py` vẽ thêm `results/figures/fig_ckr2_vong2.png` (Hình 4.8); các bảng kết quả không đổi.
- Lỗi có sẵn trong báo cáo, sửa luôn ở bản mới: vài từ tiếng Anh và đường dẫn bị hỏng do thay từ hàng loạt (ví dụ "security mô hìnhs", "mô hình.tflite", "ai/kiểm thửs"), một tham chiếu mục sai (4.1.3 → 3.7), thụt lề lệch ở phụ lục và kết luận.
- Kiểm chứng: 82 phép đối chiếu số trong hai tệp với giá trị tính lại từ từng lần chạy, đều khớp; chạy lại 111 test (93 AI + 18 backend), đều qua.

## Bước 14 – Cập nhật kịch bản và hỏi – đáp theo vòng 2 (26/12/2026)

- Tệp mới trong `thuyet_trinh/`, các bản cũ giữ nguyên:
  - `KICH_BAN_THUYET_TRINH_CK_vong2.md` + `KichBanThuyetTrinh_CK_…_vong2.docx`, 6 trang. Lời thoại lấy từ ghi chú của slide `_vong2`. Thời lượng tính ra 5:33, gồm 72 giây demo; có sẵn năm chỗ bớt để còn khoảng 4:57.
  - `HOI_DAP_CK_vong2.md` + `HoiDap_CK_…_vong2.docx`, 20 trang, 61 câu. Trong 58 câu cũ: 30 câu sửa nội dung, 21 câu chỉ sửa chỗ dẫn slide/bảng, 7 câu giữ nguyên. Ba câu mới: A8 (vòng 2 có phải chỉnh cho đến khi đạt không), C15 (V4 v2), E12 (S1, S2).
- Sinh bằng `python report/build_talk_ck_vong2.py`. Script chỉ ghi phần khác vòng 1; câu hỏi không sửa lấy từ `build_hoidap_ck.py`.
- Số demo đo lại trên dashboard với gói vòng 2 (CSDL tạm): Ennio gafgyt/tcp 1947/2000 cửa sổ cảnh báo (vòng 1: 1994), benign 0/2000; mạng giả lập seed 7: lai V1 mất V8 ở bước 198, lai V3 giữ được 400 bước với 58 lần MTD (vòng 1: 57).
- Còn lại từ vòng 1: hình ở slide 9 (57 lần MTD); kịch bản có dặn nói rõ khi chiếu. Ảnh dashboard ở slide 11 được thay ở bước 15.
- Thời lượng tính theo tốc độ nói của kịch bản vòng 1, chưa bấm giờ khi nói thật.
- Kiểm chứng: 217 phép đối chiếu đều khớp (số liệu tính lại từ kết quả thô; số slide, bảng, mục có thật trong bản mới; lời thoại trùng ghi chú slide; Word trùng Markdown); 111 test (93 AI + 18 backend) đều qua.

## Bước 15 – Dashboard theo vòng 2 (26/12/2026)

- Khung «Kết quả thực nghiệm»: thêm bảng CK1, CK2, CK3 của vòng 2 (`/api/experiments?which=ck1r2|ck2r2|ck3r2`) và mở sẵn vòng 2. Trên mỗi bảng có dòng ghi số mục đạt; dòng của vòng 2 nói rõ đây không phải kiểm chứng độc lập. Bảng vòng 1 và giữa kỳ giữ nguyên.
- Bảng «Hành động MTD»: cột «Kích hoạt» trước đây ghi "sự kiện (AE)" cả khi NR kích hoạt, nay chỉ ghi "sự kiện"; nhánh kích hoạt xem ở cột «Chi tiết».
- Ảnh dashboard chụp lại với gói vòng 2 (`capture_dashboard_ck.py`, thêm `--suffix` và `--width`), ảnh vòng 1 giữ nguyên:
  - Slide 11: Ennio 1947/2000 (NR), lai V3 giữ V8 với 58 lần MTD.
  - Hình 3.2 của báo cáo: cùng nội dung, chụp ở cửa sổ 900 px nên chữ to hơn khoảng 1,4 lần.
  - Slide 7 (lai V1, bước 198, 27 lần MTD): nội dung không đổi giữa hai vòng; thay vì ảnh cũ bị bóp ngang 43%.
- Báo cáo `_vong2`: sửa theo chú thích Hình 3.2, câu về API ở 3.7.2 và câu về bộ chọn bảng ở 3.7.3; vẫn 44 trang.
- Kịch bản và hỏi – đáp `_vong2`: sửa bốn câu còn nói ảnh và bảng là của vòng 1.
- Còn lại từ vòng 1: notebook và hình ở slide 9 (57 lần MTD).
- Kiểm chứng: mọi ô của năm bảng CK1–CK3 kiểm tra trùng CSV gốc; phát lại và mô phỏng trên trình duyệt ra đúng số trong kịch bản; 214 phép đối chiếu kịch bản và hỏi – đáp đều khớp; 111 test (93 AI + 18 backend) đều qua.
