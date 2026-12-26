# Chạy lại toàn bộ phần tính toán của DT043-CK (cuối kỳ): môi trường → dữ liệu → kiểm thử → phần giữa kỳ (bỏ qua nếu đã có kết quả)
# → CK1 bắt flood tcp/udp → CK2 MTD lai vòng kín → CK3 học liên kết → đối chiếu tiêu chí → gói triển khai V3.
# Script KHÔNG sinh lại báo cáo Word/slide (xem README mục 2, bước 20–22).
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:PYTHONIOENCODING = "utf-8"
if (-not (Test-Path ".venv")) { py -3.11 -m venv .venv; .venv\Scripts\python -m pip install -r requirements.txt }
$py = ".venv\Scripts\python.exe"

# Lệnh ngoài (python) không làm dừng script khi lỗi dù có $ErrorActionPreference, nên kiểm tra mã thoát từng bước.
function Step([string]$name, [scriptblock]$cmd) {
    Write-Host "== $name"
    & $cmd
    if ($LASTEXITCODE -ne 0) { throw "Bước '$name' lỗi (mã thoát $LASTEXITCODE)" }
}

Step "Ghi cấu hình máy" { & $py ai/scripts/00_env_info.py }
if (-not (Test-Path "data/MANIFEST.sha256")) { Step "Tải dữ liệu" { & $py ai/scripts/01_download.py } }
Step "Kiểm tra checksum" { & $py ai/scripts/02_verify_manifest.py }
if (-not (Test-Path "data/processed")) { Step "Chuẩn bị dữ liệu" { & $py ai/scripts/03_prepare.py } }
Step "EDA" { & $py ai/scripts/03b_eda.py }
Step "Kiểm thử" { & $py -m pytest ai/tests backend/tests -q }
# Bỏ qua các lần chạy đã có metrics.json; chỉ chạy đủ 4–5 giờ khi results/raw còn trống.
Step "Ma trận thí nghiệm" { & $py ai/scripts/04_run_matrix.py E1_baseline E4_light E3_iforest E2_global E2_shared_pdnorm `
    E4_tiny_L5 E4_tiny_L3 E4_tiny_L1 E4_tiny_L01 E4_tiny_L001 E6_leak E9_robust E9_poison_1 E9_poison_5 --workers 2 }
Step "Edge benchmark" { & $py ai/scripts/05_bench_edge.py }
Step "Mô phỏng MTD" { & $py ai/scripts/07_mtd_sim.py }
Step "Tái lập bài báo chính (E11)" { & $py ai/scripts/10_tharm_paper_replication.py }
Step "Vẽ lại hình của bài báo" { & $py ai/scripts/11_paper_figures.py }
Step "Tái hiện thêm kết quả bài báo (E12)" { & $py ai/scripts/12_masud_full_repro.py }
Step "Hậu kiểm ngưỡng" { & $py ai/scripts/09_posthoc_threshold.py }
Step "Tổng hợp bảng/hình" { & $py ai/scripts/06_aggregate.py }
# ---- cuối kỳ (mỗi script bỏ qua lần chạy đã có kết quả)
Step "CK1 – ma trận bắt flood tcp/udp" { & $py ai/scripts/13_ck1_flood.py --workers 3 }
Step "CK1 – tổng hợp" { & $py ai/scripts/14_ck1_aggregate.py }
Step "CK1 – edge benchmark (máy rảnh)" { & $py ai/scripts/15_ck1_bench.py }
Step "Xuất gói triển khai V3" { & $py ai/scripts/08_export_deploy.py }
Step "CK2 – MTD lai vòng kín trên mạng giả lập" { & $py ai/scripts/16_ck2_mtd_emulation.py }
Step "CK3 – học liên kết" { & $py ai/scripts/17_ck3_fl.py --workers 3 }
Step "CK3 – tổng hợp" { & $py ai/scripts/18_ck3_aggregate.py }
Step "Đối chiếu tiêu chí cuối kỳ" { & $py ai/scripts/19_ck_criteria.py }
# ---- vòng 2: tailieu/docs/quy_trinh_vong2.md – ghi ra file riêng (ckr2_*, ck2r2_*, CK1r2, CK3r2), không đè kết quả vòng 1
Step "Vòng 2 – chọn cấu hình V4 trên benign" { & $py ai/scripts/22_ck_r2_select_v4.py }
Step "Vòng 2 – CK1" { & $py ai/scripts/23_ck_r2_run.py ck1 --workers 2 }
Step "Vòng 2 – CK3 mốc tập trung" { & $py ai/scripts/23_ck_r2_run.py central --workers 1 }
Step "Vòng 2 – CK3 học liên kết" { & $py ai/scripts/23_ck_r2_run.py ck3 --workers 3 }
Step "Vòng 2 – CK2" { & $py ai/scripts/16_ck2_mtd_emulation.py --ck1 CK1r2 }
Step "Vòng 2 – edge benchmark (máy rảnh)" { & $py ai/scripts/15_ck1_bench.py --ck1 CK1r2 }
Step "Vòng 2 – xuất gói triển khai V3" { & $py ai/scripts/08_export_deploy.py --exp CK1r2 }
Step "Vòng 2 – đối chiếu 7 tiêu chí" { & $py ai/scripts/24_ck_r2_aggregate.py }
Write-Host "Xong. Báo cáo Word và slide không bị thay đổi. Chạy demo: $py -m uvicorn backend.app.main:app --port 8000"
