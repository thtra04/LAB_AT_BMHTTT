"""Chụp ảnh dashboard cuối kỳ cho báo cáo/slide (Playwright + Edge; chạy bằng Python hệ thống có playwright).

Chạy tại DT043-CK/src (sau 08_export_deploy.py và 16_ck2_mtd_emulation.py):
    python report/capture_dashboard_ck.py
Đầu ra: results/figures/demo_dashboard_ck.png (phát lại Ennio gafgyt/tcp với V3 + mạng giả lập lai V3),
        results/figures/demo_emulation_ck.png (mạng giả lập lai V1, kẻ tấn công né tránh, seed 7 – bước cuối).
Hai ảnh trên là của vòng 1. Gói đang triển khai là vòng 2 nên khi chụp lại phải thêm hậu tố để không ghi đè:
    python report/capture_dashboard_ck.py --suffix _vong2                        (Slide 11)
    python report/capture_dashboard_ck.py --suffix _vong2_baocao --width 900     (Hình 3.2 của báo cáo, chữ to hơn)
Backend chạy với CSDL tạm, không đụng CSDL demo.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "results" / "figures"
PORT = 8012


def main() -> None:
    from playwright.sync_api import sync_playwright

    ap = argparse.ArgumentParser()
    ap.add_argument("--suffix", default="", help="hậu tố tên ảnh, ví dụ _vong2")
    ap.add_argument("--width", type=int, default=1280, help="bề rộng cửa sổ (px); càng hẹp thì chữ trong ảnh càng to")
    args = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="dt043ck_shot_")
    env = dict(os.environ, DT043_DB=str(Path(tmp) / "shot.sqlite3"), PYTHONIOENCODING="utf-8")
    py = ROOT / ".venv" / "Scripts" / "python.exe"
    srv = subprocess.Popen([str(py), "-m", "uvicorn", "backend.app.main:app", "--port", str(PORT)], cwd=ROOT, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{PORT}"
    try:
        for _ in range(120):
            try:
                if json.load(urllib.request.urlopen(base + "/api/health"))["models_loaded"] == 9:
                    break
            except Exception:  # noqa: BLE001
                time.sleep(1)
        else:
            raise RuntimeError("backend không lên")
        with sync_playwright() as p:
            br = p.chromium.launch(channel="msedge")
            page = br.new_page(viewport={"width": args.width, "height": 1000}, device_scale_factor=2)
            page.goto(base + "/")
            page.wait_for_selector("#devices tbody tr")

            # 1) phát lại flood tcp của Ennio – loại giữa kỳ bỏ sót hoàn toàn
            page.select_option("#r-device", "Ennio_Doorbell")
            page.select_option("#r-segment", "gafgyt/tcp")
            page.click("#replay-form button")
            page.wait_for_function("document.querySelector('#replay-summary').textContent.length > 0 && "
                                   "!document.querySelector('#replay-summary').textContent.includes('Đang chạy')")
            time.sleep(1.0)
            replay = page.locator("section:has(#replay-form)").screenshot()

            def emulate(policy: str) -> bytes:
                page.select_option("#e-policy", policy)
                page.select_option("#e-attacker", "evasive")
                page.fill("#e-seed", "7")
                page.click("#emu-form button[type=submit]")
                page.wait_for_function("document.querySelector('#emu-summary').textContent.length > 0 && "
                                       "!document.querySelector('#emu-summary').textContent.includes('Đang mô phỏng')")
                page.evaluate("(()=>{const s=document.querySelector('#e-step');s.value=s.max;"
                              "s.dispatchEvent(new Event('input'))})()")
                time.sleep(0.8)
                return page.locator("#emu-card").screenshot()

            emu_v1 = emulate("hybrid_V1")
            emu_v3 = emulate("hybrid_V3")
            br.close()
    finally:
        srv.terminate()

    FIG.mkdir(parents=True, exist_ok=True)
    a, b = Image.open(io.BytesIO(replay)).convert("RGB"), Image.open(io.BytesIO(emu_v3)).convert("RGB")
    w = max(a.width, b.width)
    out = Image.new("RGB", (w, a.height + b.height + 24), "white")
    out.paste(a, (0, 0))
    out.paste(b, (0, a.height + 24))
    dash, emu = FIG / f"demo_dashboard_ck{args.suffix}.png", FIG / f"demo_emulation_ck{args.suffix}.png"
    out.save(dash, optimize=True)
    Image.open(io.BytesIO(emu_v1)).convert("RGB").save(emu, optimize=True)
    print("Đã lưu", dash, "và", emu)


if __name__ == "__main__":
    main()
