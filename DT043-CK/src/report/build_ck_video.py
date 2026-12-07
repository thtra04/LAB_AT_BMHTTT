"""Video mẫu thuyết trình CUỐI KỲ (~5 phút): slide + demo thật trên dashboard (quay bằng Playwright) + phụ đề lời thoại
+ đồng hồ; kèm kịch bản .md + .docx sinh từ CÙNG dòng thời gian (lời thoại lấy từ report/deck_ck.json – cũng là ghi chú
người nói trong slide), để slide, kịch bản và video khớp nhau.

Chạy tại DT043-CK/src (Python hệ thống có playwright, pymupdf, pillow, imageio-ffmpeg, python-docx; cần slide PDF và gói
triển khai V3 + artifacts/emulation):
    python report/build_ck_video.py              # kịch bản + video
    python report/build_ck_video.py --md-only    # chỉ kịch bản
Đầu ra: ../tailieu/thuyet_trinh/KICH_BAN_THUYET_TRINH_CK.md, KichBanThuyetTrinh_CK_DT043_1150080120_HoangThanhTra.docx,
        ../tailieu/video/Video_mau_thuyet_trinh_CK_DT043.mp4 (video/ không commit)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DOCS = ROOT.parent / "tailieu"
sys.path.insert(0, str(HERE))
D = json.loads((HERE / "deck_ck.json").read_text(encoding="utf-8"))
SLIDES_PDF = DOCS / "thuyet_trinh" / "SlideThuyetTrinh_CK_DT043_1150080120_HoangThanhTra.pdf"
OUT_MD = DOCS / "thuyet_trinh" / "KICH_BAN_THUYET_TRINH_CK.md"
OUT_DOCX = DOCS / "thuyet_trinh" / "KichBanThuyetTrinh_CK_DT043_1150080120_HoangThanhTra.docx"
OUT_MP4 = DOCS / "video" / "Video_mau_thuyet_trinh_CK_DT043.mp4"
W, H = 1920, 1080
CW, CH = 1564, 880
CX = (W - CW) // 2
PANEL_Y = CH
TARGET = 300                      # tổng thời lượng (giây)
DEMO_LEN = 72

# (số slide, tiêu đề, khóa lời thoại trong deck_ck.json)
BEFORE = [(1, "Mở đầu", "title"), (2, "Ba lỗ hổng giữa kỳ", "gaps"), (3, "CK1 – nguyên nhân gốc", "cause"),
          (4, "CK1 – phương pháp NR", "method"), (5, "CK1 – kết quả", "ck1res"), (6, "CK1 – cái giá", "ck1cost"),
          (7, "CK2 – mạng giả lập", "ck2design")]
AFTER = [(8, "CK2 – kết quả", "ck2res"), (9, "CK2 – một lần chạy", "ck2trace"), (10, "CK3 – học liên kết", "ck3"),
         (12, "Đối chiếu tiêu chí", "criteria"), (13, "Kết luận", "conclusion")]


def demo_steps():
    dm = D["demo"]
    return [
        dict(key="health", action="Chỉ vào ô trạng thái và bảng «Thiết bị & model»",
             say=dm["health"], expect="9 model V3 (V1 int8 + NR), 0 lỗi gói"),
        dict(key="tcp", action="Chọn Ennio_Doorbell · gafgyt/tcp · 2000 mẫu → «Phát lại»",
             say=dm["tcp"], expect=dm["tcp_expect"]),
        dict(key="benign", action="Chọn Ennio_Doorbell · benign → «Phát lại»", say=dm["benign"], expect=dm["benign_expect"]),
        dict(key="emu_v1", action="Khung «Mạng giả lập»: lai V1, kẻ tấn công né tránh → «Mô phỏng», bấm «Phát»",
             say=dm["emu_v1"], expect=dm["emu_v1_expect"]),
        dict(key="emu_v3", action="Đổi sang lai V3 → «Mô phỏng», bấm «Phát», rồi Alt + Tab về PowerPoint (Slide 8)",
             say=dm["emu_v3"], expect=dm["emu_v3_expect"]),
    ]


def timeline():
    """Chia thời gian cho slide theo độ dài lời thoại (tốc độ nói đều), demo cố định DEMO_LEN giây."""
    items = BEFORE + AFTER
    chars = {k: len(" ".join(D["narr"][k])) for _, _, k in items}
    per = (TARGET - DEMO_LEN) / sum(chars.values())
    segs, t = [], 0.0
    for sl, title, k in BEFORE:
        d = max(8, round(chars[k] * per))
        segs.append(dict(kind="slide", slide=sl, title=title, key=k, start=round(t), end=round(t + d), lines=D["narr"][k]))
        t += d
    segs.append(dict(kind="demo", start=round(t), end=round(t + DEMO_LEN), title="DEMO trực tiếp", steps=demo_steps()))
    t += DEMO_LEN
    for sl, title, k in AFTER:
        d = max(8, round(chars[k] * per))
        segs.append(dict(kind="slide", slide=sl, title=title, key=k, start=round(t), end=round(t + d), lines=D["narr"][k]))
        t += d
    for a, b in zip(segs, segs[1:]):
        b["start"] = a["end"]
    return segs


SEGMENTS = timeline()
TOTAL = SEGMENTS[-1]["end"]


def fmt(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def cues():
    """Danh sách (bắt đầu, kết thúc, đoạn, chỉ số câu/bước, văn bản) cho phụ đề."""
    out = []
    for s in SEGMENTS:
        if s["kind"] == "demo":
            n = len(s["steps"])
            L = (s["end"] - s["start"]) / n
            for i, st in enumerate(s["steps"]):
                out.append((s["start"] + i * L, s["start"] + (i + 1) * L, s, i, st["say"]))
        else:
            tot = sum(len(x) for x in s["lines"])
            a = s["start"]
            for i, x in enumerate(s["lines"]):
                b = a + (s["end"] - s["start"]) * len(x) / tot
                out.append((a, b, s, i, x))
                a = b
    return out


# ---------------------------------------------------------------- kịch bản
def build_md():
    L = ["# KỊCH BẢN THUYẾT TRÌNH CUỐI KỲ – DT043-CK (~5 phút, có demo)", "",
         "Sinh tự động bởi `report/build_ck_video.py` từ cùng dòng thời gian với video mẫu; lời thoại trùng ghi chú người "
         "nói trong slide. Sinh viên: Hoàng Thanh Trà – 1150080120 – 11_ĐHCNPM_2.", "",
         "## 1. Chuẩn bị trước khi quay", "",
         "1. Trong `DT043-CK/src`: `.venv\\Scripts\\python -m uvicorn backend.app.main:app --port 8000`, chờ ô trạng thái "
         "báo 9 model.",
         "2. Mở `http://127.0.0.1:8000/` (zoom 125%) và slide `SlideThuyetTrinh_CK_…pptx` ở chế độ trình chiếu.",
         "3. Dự phòng nếu server không chạy: chiếu Slide 7 và Slide 11 (ảnh dashboard) và đọc kết quả ở mục 3.", "",
         "## 2. Dòng thời gian", "", "| Thời điểm | Slide / thao tác | Lời thoại |", "|---|---|---|"]
    for s in SEGMENTS:
        if s["kind"] == "demo":
            n = len(s["steps"])
            Ld = (s["end"] - s["start"]) / n
            for i, st in enumerate(s["steps"]):
                L.append(f"| {fmt(s['start'] + i * Ld)} | **DEMO {i + 1}/{n}:** {st['action']} | {st['say']} |")
        else:
            L.append(f"| {fmt(s['start'])}–{fmt(s['end'])} | **Slide {s['slide']}** · {s['title']} | {' '.join(s['lines'])} |")
    L += ["", "## 3. Kết quả mong đợi khi demo", "", "| Bước | Kết quả trên màn hình |", "|---|---|"]
    demo = next(s for s in SEGMENTS if s["kind"] == "demo")
    for i, st in enumerate(demo["steps"], 1):
        L.append(f"| {i}. {st['action']} | {st['expect']} |")
    L += ["", "## 4. Số liệu cần nhớ", "", "| Mục | Giá trị |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in D["numbers"]]
    L += ["", "## 5. Câu hỏi có thể gặp", ""]
    for q, a in D["qa"]:
        L += [f"**H: {q}**", "", f"Đ: {a}", ""]
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("đã ghi", OUT_MD, f"(tổng {fmt(TOTAL)})")


def build_docx():
    import pandas as pd

    from docx_helpers import Report
    R = Report()
    R.para("KỊCH BẢN THUYẾT TRÌNH CUỐI KỲ – DT043-CK", bold=True, size=15, align="center")
    R.para(f"Hoàng Thanh Trà – MSSV 1150080120 – Lớp 11_ĐHCNPM_2 · Thời lượng {fmt(TOTAL)} (có demo)", align="center")
    R.h2("1. Dòng thời gian")
    rows = []
    for s in SEGMENTS:
        if s["kind"] == "demo":
            n = len(s["steps"])
            Ld = (s["end"] - s["start"]) / n
            rows += [[fmt(s["start"] + i * Ld), f"DEMO {i + 1}/{n}: {st['action']}", st["say"]] for i, st in
                     enumerate(s["steps"])]
        else:
            rows.append([f"{fmt(s['start'])}–{fmt(s['end'])}", f"Slide {s['slide']} · {s['title']}", " ".join(s["lines"])])
    R.table(pd.DataFrame(rows, columns=["Thời điểm", "Slide / thao tác", "Lời thoại"]), font=9,
            col_widths_cm=[2.0, 4.5, 9.5])
    R.h2("2. Kết quả mong đợi khi demo")
    demo = next(s for s in SEGMENTS if s["kind"] == "demo")
    R.table(pd.DataFrame([[st["action"], st["expect"]] for st in demo["steps"]], columns=["Bước", "Kết quả"]), font=9,
            col_widths_cm=[8.0, 8.0])
    R.h2("3. Số liệu cần nhớ")
    R.table(pd.DataFrame(D["numbers"], columns=["Mục", "Giá trị"]), font=9, col_widths_cm=[5.0, 11.0])
    R.h2("4. Câu hỏi có thể gặp")
    for q, a in D["qa"]:
        R.para(f"**H: {q}**")
        R.para("Đ: " + a)
    R.save(OUT_DOCX)
    print("đã ghi", OUT_DOCX)


# ---------------------------------------------------------------- dựng hình
def fonts():
    from PIL import ImageFont
    f = "C:/Windows/Fonts/"
    return {"text": ImageFont.truetype(f + "segoeui.ttf", 34), "bold": ImageFont.truetype(f + "segoeuib.ttf", 30),
            "small": ImageFont.truetype(f + "segoeui.ttf", 26), "act": ImageFont.truetype(f + "segoeuib.ttf", 30)}


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def panel_frame(t, seg, cue_text, content=None, step=None):
    from PIL import Image, ImageDraw
    F = fonts()
    img = Image.new("RGBA", (W, H), (17, 17, 17, 255) if content is not None else (0, 0, 0, 0))
    if content is not None:
        img.paste(content, (CX, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, PANEL_Y, W, H], fill=(24, 28, 36, 255))
    d.rectangle([0, PANEL_Y, int(W * t / TOTAL), PANEL_Y + 6], fill=(56, 189, 248, 255))
    label = f"DEMO · bước {step + 1}/{len(seg['steps'])}" if step is not None else f"Slide {seg['slide']} · {seg['title']}"
    d.text((40, PANEL_Y + 16), label, font=F["bold"], fill=(56, 189, 248, 255))
    clock = f"{fmt(t)} / {fmt(TOTAL)}"
    d.text((W - 40 - d.textlength(clock, font=F["bold"]), PANEL_Y + 16), clock, font=F["bold"], fill=(250, 204, 21, 255))
    y = PANEL_Y + 60
    if step is not None:
        d.text((40, y), "Thao tác: " + seg["steps"][step]["action"], font=F["act"], fill=(250, 204, 21, 255))
        y += 42
        for ln in wrap(d, "Nói: " + cue_text, F["small"], W - 80)[:2]:
            d.text((40, y), ln, font=F["small"], fill=(255, 255, 255, 255))
            y += 34
    else:
        for ln in wrap(d, cue_text, F["text"], W - 80)[:3]:
            d.text((40, y), ln, font=F["text"], fill=(255, 255, 255, 255))
            y += 42
    return img


def render_slides():
    import fitz
    from PIL import Image
    doc = fitz.open(SLIDES_PDF)
    out = {}
    for s in SEGMENTS:
        if s["kind"] == "slide":
            page = doc[s["slide"] - 1]
            pix = page.get_pixmap(matrix=fitz.Matrix(CW / page.rect.width, CH / page.rect.height))
            out[s["slide"]] = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).resize((CW, CH))
    return out


def record_demo(tmp, port=8011):
    """Bật backend (CSDL tạm), thao tác dashboard bằng Playwright và quay phần demo; trả về (video, giây bắt đầu)."""
    from playwright.sync_api import sync_playwright
    env = dict(os.environ, DT043_DB=str(Path(tmp) / "demo.sqlite3"), PYTHONIOENCODING="utf-8")
    py = ROOT / ".venv" / "Scripts" / "python.exe"
    srv = subprocess.Popen([str(py), "-m", "uvicorn", "backend.app.main:app", "--port", str(port)], cwd=ROOT, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                if json.load(urllib.request.urlopen(base + "/api/health"))["models_loaded"] == 9:
                    break
            except Exception:  # noqa: BLE001
                time.sleep(1)
        else:
            raise RuntimeError("backend không lên")
        demo = next(s for s in SEGMENTS if s["kind"] == "demo")
        step_len = (demo["end"] - demo["start"]) / len(demo["steps"])
        with sync_playwright() as p:
            br = p.chromium.launch(channel="msedge")
            ctx = br.new_context(viewport={"width": CW, "height": CH}, record_video_dir=tmp,
                                 record_video_size={"width": CW, "height": CH})
            page = ctx.new_page()
            t_video = time.time()
            page.goto(base + "/")
            page.wait_for_selector("#devices tbody tr")
            page.evaluate("document.body.style.zoom='1.25'")
            page.add_style_tag(content="#fc{position:fixed;z-index:9999;width:26px;height:26px;border-radius:50%;"
                                       "background:rgba(239,68,68,.85);border:3px solid #fff;pointer-events:none;"
                                       "transition:left .7s ease,top .7s ease;left:760px;top:420px;"
                                       "box-shadow:0 0 0 6px rgba(239,68,68,.25)}")
            page.evaluate("document.body.insertAdjacentHTML('beforeend','<div id=fc></div>')")

            def point(sel):
                box = page.locator(sel).first.bounding_box()
                if box:
                    page.evaluate(f"(()=>{{const c=document.getElementById('fc');c.style.left='{box['x'] + box['width'] / 2 - 13}px';"
                                  f"c.style.top='{box['y'] + box['height'] / 2 - 13}px'}})()")
                time.sleep(0.9)

            def scroll(sel):
                page.evaluate(f"document.querySelector('{sel}').scrollIntoView({{behavior:'smooth',block:'start'}})")
                time.sleep(1.2)

            def replay(device, segment):
                point("#r-device")
                page.select_option("#r-device", device)
                time.sleep(0.5)
                point("#r-segment")
                page.select_option("#r-segment", segment)
                time.sleep(0.5)
                point("#replay-form button")
                page.click("#replay-form button")
                page.wait_for_function("!document.querySelector('#replay-summary').textContent.includes('Đang chạy')")

            def emulate(policy):
                scroll("#emu-card")
                point("#e-policy")
                page.select_option("#e-policy", policy)
                page.select_option("#e-attacker", "evasive")
                time.sleep(0.5)
                point("#emu-form button[type=submit]")
                page.click("#emu-form button[type=submit]")
                page.wait_for_function("!document.querySelector('#emu-summary').textContent.includes('Đang mô phỏng')")
                time.sleep(0.6)
                point("#e-play")
                page.click("#e-play")

            actions = {
                "health": lambda: (point("#health"), time.sleep(2.5), point("#devices tbody tr")),
                "tcp": lambda: (scroll("#replay-form"), replay("Ennio_Doorbell", "gafgyt/tcp"), point("#replay-summary"),
                                time.sleep(1.5), point("#chart")),
                "benign": lambda: (replay("Ennio_Doorbell", "benign"), point("#replay-summary")),
                "emu_v1": lambda: (emulate("hybrid_V1"), time.sleep(2), point("#emu-svg")),
                "emu_v3": lambda: (emulate("hybrid_V3"), time.sleep(2), point("#emu-svg")),
            }
            steps = [actions[st["key"]] for st in demo["steps"]]
            t_start = time.time()
            for i, fn in enumerate(steps):
                time.sleep(max(0, t_start + i * step_len - time.time()))
                fn()
            time.sleep(max(0, t_start + len(steps) * step_len - time.time()) + 1)
            video = page.video.path()
            ctx.close()
            br.close()
        return video, t_start - t_video
    finally:
        srv.terminate()


def build_video():
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    tmp = tempfile.mkdtemp(prefix="dt043ck_video_")
    slides = render_slides()
    cl = cues()

    def cue_at(t):
        return next(c for c in cl if c[0] <= t + 0.5 < c[1] or (c[1] == TOTAL and t + 0.5 >= c[0]))

    demo = next(s for s in SEGMENTS if s["kind"] == "demo")
    spans = [("p1", 0, demo["start"]), ("demo", demo["start"], demo["end"]), ("p2", demo["end"], TOTAL)]
    parts = []
    for name, a, b in spans:
        fdir = Path(tmp) / name
        fdir.mkdir()
        for k, t in enumerate(range(a, b)):
            _, _, seg, i, txt = cue_at(t)
            frame = panel_frame(t, seg, txt, None, i) if seg["kind"] == "demo" else \
                panel_frame(t, seg, txt, slides[seg["slide"]]).convert("RGB")
            frame.save(fdir / f"f{k:04d}.png")
        parts.append((name, fdir, b - a))
    video, offset = record_demo(tmp)
    files = []
    for name, fdir, dur in parts:
        out = Path(tmp) / f"{name}.mp4"
        if name == "demo":
            cmd = [ff, "-y", "-i", video, "-framerate", "1", "-i", str(fdir / "f%04d.png"), "-filter_complex",
                   f"[0:v]trim=start={offset:.2f}:duration={dur},setpts=PTS-STARTPTS,fps=30,"
                   f"pad={W}:{H}:{CX}:0:color=0x111111[b];[1:v]fps=30[o];[b][o]overlay=0:0,format=yuv420p",
                   "-t", str(dur), "-c:v", "libx264", "-crf", "20", "-preset", "medium", str(out)]
        else:
            cmd = [ff, "-y", "-framerate", "1", "-i", str(fdir / "f%04d.png"), "-vf", "fps=30,format=yuv420p",
                   "-t", str(dur), "-c:v", "libx264", "-crf", "20", "-preset", "medium", str(out)]
        subprocess.run(cmd, check=True, capture_output=True)
        files.append(out)
    lst = Path(tmp) / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in files), encoding="utf-8")
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ff, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart",
                    str(OUT_MP4)], check=True, capture_output=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("đã ghi", OUT_MP4, f"{OUT_MP4.stat().st_size / 1e6:.1f} MB, {fmt(TOTAL)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    build_md()
    build_docx()
    if "--md-only" not in sys.argv:
        build_video()
