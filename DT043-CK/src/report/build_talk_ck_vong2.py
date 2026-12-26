"""Kịch bản nói và bộ hỏi – đáp theo bản vòng 2 (đi cùng slide và báo cáo có đuôi `_vong2`).

Tệp này chỉ ghi phần KHÁC vòng 1: câu hỏi không sửa lấy nguyên từ build_hoidap_ck.py, lời thoại lấy từ ghi chú người nói
của slide `_vong2`, tốc độ nói lấy từ build_ck_video.py. Kịch bản và hỏi – đáp vòng 1 không bị ghi đè.

Chạy tại DT043-CK/src (Python hệ thống, cần python-pptx, python-docx, pandas):
    python report/build_talk_ck_vong2.py
Đầu ra ở ../tailieu/thuyet_trinh/: KICH_BAN_THUYET_TRINH_CK_vong2.md, KichBanThuyetTrinh_CK_…_vong2.docx,
                                   HOI_DAP_CK_vong2.md, HoiDap_CK_…_vong2.docx
Số demo đo trên dashboard với gói CK1r2 (26/12/2026). Số vòng 2 lấy từ results/tables/ck*r2_*.csv.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt
from pptx import Presentation

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_ck_video as KB  # noqa: E402
import build_hoidap_ck as HD  # noqa: E402
from docx_helpers import Report  # noqa: E402

DOCS = HERE.parent.parent / "tailieu" / "thuyet_trinh"
TAIL = "DT043_1150080120_HoangThanhTra_vong2"
SLIDES = DOCS / f"SlideThuyetTrinh_CK_{TAIL}.pptx"
SV = "Hoàng Thanh Trà – MSSV 1150080120 – Lớp 11_ĐHCNPM_2"

# =============================================================== kịch bản nói
TITLES = {n: t for n, t, _ in KB.BEFORE + KB.AFTER} | {13: "Vòng 2", 14: "Kết luận"}
BEFORE, AFTER = [1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 12, 13, 14]
SEC_PER_CHAR = (KB.TARGET - KB.DEMO_LEN) / sum(len(" ".join(KB.D["narr"][k])) for *_, k in KB.BEFORE + KB.AFTER)
SILENT = re.compile(r"\s*\(Dashboard hiện dùng.*\)$", re.S)      # ghi chú thao tác ở Slide 9, không tính giờ nói

PREP = [                                      # dòng bắt đầu bằng "$ " là lệnh, in riêng một dòng
    "Trong `DT043-CK/src`, bật server rồi chờ ô trạng thái báo «API OK · 9 model»:",
    "$ .venv\\Scripts\\python -m uvicorn backend.app.main:app --port 8000",
    "Mở `http://127.0.0.1:8000/` (zoom 125%) và slide có đuôi `_vong2` ở chế độ trình chiếu.",
    "Thử trước một lượt: Ennio_Doorbell · gafgyt/tcp phải ra 1947/2000 và k*=50. Nếu ra 1994/2000 thì server đang nạp gói "
    "vòng 1; xuất lại gói bằng lệnh sau rồi bật lại server:",
    "$ .venv\\Scripts\\python ai/scripts/08_export_deploy.py --exp CK1r2",
    "Khi demo chỉ dùng ba khung đầu trang. Khung «Kết quả thực nghiệm» ở cuối trang mở sẵn bảng vòng 2; nếu được hỏi số vòng 1 "
    "thì chọn bảng vòng 1 trong danh sách.",
    "Dự phòng nếu server không chạy: chiếu Slide 7 và Slide 11 (ảnh dashboard). Ảnh ở hai slide này trùng số demo.",
]

DEMO = [
    dict(action="Chỉ vào ô trạng thái và bảng «Thiết bị & model»",
         say="Backend đã nạp 9 gói V3: mỗi thiết bị một model V1 int8 kèm bộ đếm NR, có kiểm tra SHA-256. Đây là bản V3 của "
             "vòng 2, em giải thích ở cuối bài.",
         expect="«API OK · 9 model»; bảng có 9 dòng V3 (V1 int8 + NR)"),
    dict(action="Chọn Ennio_Doorbell · gafgyt/tcp · 2000 mẫu → «Phát lại»",
         say="Phát lại flood tcp của Ennio – đúng loại giữa kỳ bỏ sót hoàn toàn: nay 1947 trên 2000 cửa sổ cảnh báo, lý do NR. "
             "53 cửa sổ đầu chưa báo vì NR chờ đủ 50 gói nguồn mới.",
         expect="1947/2000 cửa sổ cảnh báo; AE 0, NR 1947 (n=100, k*=50); tạo cảnh báo lý do NR và 2 hành động MTD"),
    dict(action="Chọn Ennio_Doorbell · benign → «Phát lại»",
         say="Còn benign của Ennio: 0 cửa sổ cảnh báo.",
         expect="0/2000 cửa sổ cảnh báo"),
    dict(action="Khung «Mạng giả lập»: chính sách «Lai – V1», kẻ tấn công «Né tránh», T = 60, seed 7 → «Chạy mô phỏng», "
                "bấm «Phát»",
         say="Mạng giả lập, kẻ tấn công né tránh, MTD lai dùng V1: kẻ tấn công chiếm được V8 ở bước 198 dù đã có 27 lần MTD "
             "(24 do cảnh báo).",
         expect="V8 bị chiếm ở bước 198; 27 lần MTD (sự kiện 24, chu kỳ 3, vô ích 6)"),
    dict(action="Đổi sang «Lai – V3» → «Chạy mô phỏng», bấm «Phát», rồi Alt + Tab về PowerPoint (Slide 8)",
         say="Đổi sang V3: V8 được giữ suốt 400 bước với 58 lần MTD, 51 lần do cảnh báo. Em quay lại slide.",
         expect="Giữ được V8 trong 400 bước; 58 lần MTD (sự kiện 51, chu kỳ 7, vô ích 14)"),
]

# (slide, đoạn bỏ – None là cả slide, đoạn nói thay, hướng dẫn)
CUTS = [
    (9, None, "", "Bỏ qua cả slide nếu demo đã chạy, vì demo vừa chiếu đúng tình huống này."),
    (8, "Với kẻ tấn công hỗn hợp, khoảng cách nhỏ hơn: 10% so với 0% – V1 chỉ để lọt những lúc bot đang flood tcp/udp đúng khi "
        "đi qua máy ảo mà nó không thấy.", "", "Bỏ câu về kẻ tấn công hỗn hợp; số liệu đã có trong bảng trên slide."),
    (10, "Đầu độc dữ liệu của một client gần như không ảnh hưởng: FedAvg +0,014, median +0,030. ", "",
     "Bỏ câu về đầu độc dữ liệu."),
    (10, "nhưng macro-F1 lại dao động từ −0,144 đến +0,339 tùy seed, vì ngưỡng cục bộ biến model hỏng thành thước đo khoảng cách",
     "mà macro-F1 không cho thấy điều đó",
     "Thay đoạn \"nhưng macro-F1 lại dao động… thước đo khoảng cách\" bằng \"mà macro-F1 không cho thấy điều đó\"."),
    (12, " – CK-RQ2, CK-RQ3, CK-RQ5; không đạt CK-RQ1, CK-RQ4, CK-RQ6(a), CK-RQ6(b)", "",
     "Chỉ nói \"đạt 3 trên 7 mục\", không đọc mã từng mục."),
]

NUMBERS = [
    ["Tiêu chí", "Đạt 3/7, theo tiêu chí chốt trước", "Đạt 7/7, ngưỡng không đổi, không phải kiểm chứng độc lập"],
    ["Nguyên nhân gốc", "99,9% gói flood tcp có IP nguồn mới; benign 0,00%–2,7%", "Như vòng 1"],
    ["NR cảnh báo khi", "Có từ k* gói nguồn mới trên 100 (k* = 2–7)", "Có từ 50 gói nguồn mới trên 100"],
    ["macro-F1 của V3", "0,717 (V1 int8) → 0,997; Isolation Forest 0,886", "0,998"],
    ["V3 > V1 int8", "p = 0,0020, thắng 9/9 thiết bị", "p = 0,0020, thắng 9/9 thiết bị"],
    ["FPR của V3", "0,0016 (V1 int8) → 0,0060", "0,0016"],
    ["Recall tcp / udp của V3", "1,00 / 1,00 (V1 int8: 0,49 / 0,49)", "1,00 / 1,00"],
    ["Số gói tới cảnh báo, tcp / udp", "6 / 8", "53 / 56"],
    ["V4, không dùng NR", "macro-F1 0,717; p = 0,63 so với V1", "macro-F1 0,998; p = 0,0039 so với V1"],
    ["NR thêm trên edge", "+0,60 µs p95, 124 B", "+0,41 µs p95, 124 B"],
    ["CK2, né tránh, lai T = 60", "ASR: V1 0,877 · V3 0,003 · không MTD 1,000", "ASR: V3 0,000"],
    ["CK3, FedAvg so với tập trung", "0,701 so với 0,775 (AE đơn lẻ)", "0,998 so với 0,999 (hệ V3)"],
    ["CK3, Δ macro-F1 khi có client độc hại", "FedAvg +0,014 (đầu độc), +0,152 (khuếch đại)",
     "FedAvg −0,073 (S1), −0,297 (S2); median và trimmed-mean |Δ| ≤ 0,0005"],
]

# Câu hỏi ngắn cuối kịch bản: thay theo vị trí trong deck_ck.json, thêm câu về vòng 2 lên đầu
SHORT_QA_NEW = ["Vòng 2 đạt 7/7, có phải chỉnh cho đến khi đạt không?",
                "Bảy ngưỡng giữ nguyên, quy trình viết ra trước khi chạy và mỗi ma trận chỉ chạy một lần trên 5 seed chính thức. "
                "Nhưng em thiết kế vòng 2 sau khi đã thấy kết quả vòng 1 trên cùng tập test, nên đó không phải kiểm chứng độc "
                "lập. Theo tiêu chí chốt trước, kết quả vẫn là 3/7."]
SHORT_QA_FIX = {
    "NR có dễ bị né không?":
        "Có. Kẻ tấn công có thể không giả mạo nguồn, hoặc giữ gói nguồn mới dưới 50% (vòng 1: dưới 2–7%). Không giả mạo thì dễ "
        "truy vết, chặn theo IP. NR không thay autoencoder mà bổ sung.",
    "Sao không hạ ngưỡng autoencoder cho bắt tcp/udp?":
        "Giữa kỳ đã thử hậu kiểm: ngưỡng p75 bắt được nhưng cần cửa sổ ~1400 mẫu và FPR ~0,02. NR bắt sau hơn 50 gói với chi phí "
        "gần bằng 0.",
    "Vì sao FPR của V3 vượt 0,005?":
        "Đó là vòng 1: k sao chọn để FPR = 0 trên DSopt, nhưng đoạn benign test có đợt nhiều nguồn mới dày hơn, nên FPR lên "
        "0,0060. Vòng 2, NR chỉ báo khi ít nhất một nửa số gói đến từ nguồn mới: FPR còn 0,0016, đổi lại cảnh báo chậm hơn.",
}


def fmt(t: float) -> str:
    return KB.fmt(round(t))


def timeline() -> tuple[list[list[str]], int, list[list[str]], int]:
    """Dòng thời gian (cùng tốc độ nói với vòng 1), tổng giây, bảng cắt ngắn, tổng giây bớt được."""
    prs = Presentation(str(SLIDES))
    notes = {i: s.notes_slide.notes_text_frame.text.strip() for i, s in enumerate(prs.slides, 1) if s.has_notes_slide}
    old = {n: " ".join(KB.D["narr"][k]) for n, _, k in KB.BEFORE + KB.AFTER}
    for n in (1, 2, 3, 4, 5, 6, 7, 8, 10):
        assert notes[n] == old[n], f"ghi chú slide {n} khác vòng 1, cần xem lại phần cắt ngắn và phần demo"
    rows, t = [], 0

    def slide(n):
        nonlocal t
        d = max(8, round(len(SILENT.sub("", notes[n])) * SEC_PER_CHAR))
        rows.append([f"{fmt(t)}–{fmt(t + d)}", f"Slide {n} · {TITLES[n]}", notes[n]])
        t += d

    for n in BEFORE:
        slide(n)
    step = KB.DEMO_LEN / len(DEMO)
    for i, st in enumerate(DEMO):
        rows.append([fmt(t + i * step), f"DEMO {i + 1}/{len(DEMO)}: {st['action']}", st["say"]])
    t += KB.DEMO_LEN
    for n in AFTER:
        if n == 12:
            rows.append([fmt(t), "Slide 11 · Hệ thống demo", "Không có lời thoại, bấm qua: demo đã chiếu trực tiếp."])
        slide(n)

    cuts, saved = [], 0.0
    for n, gone, instead, how in CUTS:
        text = SILENT.sub("", notes[n])
        gone = text if gone is None else gone
        assert gone in text, f"đoạn cần bỏ không có trong ghi chú slide {n}"
        s = (len(gone) - len(instead)) * SEC_PER_CHAR
        saved += s
        cuts.append([f"Slide {n}", how, f"{s:.0f} giây"])
    return rows, t, cuts, round(saved)


def script_blocks() -> list[tuple]:
    rows, total, cuts, saved = timeline()
    qa = [SHORT_QA_NEW] + [[q, SHORT_QA_FIX.get(q, a)] for q, a in KB.D["qa"]]
    assert set(SHORT_QA_FIX) <= {q for q, _ in KB.D["qa"]}
    n_q = sum(len(qs) for _, qs in sections())
    return [
        ("title", "KỊCH BẢN THUYẾT TRÌNH CUỐI KỲ – DT043-CK (BẢN VÒNG 2)"),
        ("sub", SV),
        ("sub", f"Thời lượng {fmt(total)}, gồm {KB.DEMO_LEN} giây demo"),
        ("p", "Lời thoại trùng ghi chú người nói trong slide `_vong2`. Dài hơn bản vòng 1 khoảng nửa phút vì thêm Slide 13 "
              "(vòng 2) và một ít lời ở phần kết luận."),
        ("h1", "1. Chuẩn bị"),
        ("ol", PREP),
        ("h1", "2. Dòng thời gian"),
        ("p", "Câu trong ngoặc ở cuối Slide 7 và Slide 9 là ghi chú thao tác, không đọc. Nếu đã demo thì ở Slide 9 nói thêm: "
              "\"Hình này là lượt chạy của vòng 1\", vì demo ra 58 lần MTD còn hình ghi 57."),
        ("table", ["Thời điểm", "Slide / thao tác", "Lời thoại"], rows, [2.0, 3.8, 10.2]),
        ("h1", "3. Nếu phải gọn trong 5 phút"),
        ("p", f"Bớt năm chỗ dưới đây được khoảng {saved} giây, còn khoảng {fmt(total - saved)}. Nếu vẫn dài thì bỏ bước demo 3 "
              f"(benign), thêm {KB.DEMO_LEN / len(DEMO):.0f} giây."),
        ("table", ["Chỗ", "Bớt gì", "Bớt được"], cuts, [2.1, 11.4, 2.5]),
        ("h1", "4. Kết quả mong đợi khi demo"),
        ("p", "Kết quả hiện ngay khi bấm «Chạy mô phỏng». Nút «Phát» chỉ để minh họa, chạy khoảng 8 bước mỗi giây (400 bước mất "
              "gần 50 giây), nên không cần chờ hết."),
        ("table", ["Bước", "Kết quả trên màn hình"], [[f"{i}. {s['action']}", s["expect"]] for i, s in enumerate(DEMO, 1)],
         [8.0, 8.0]),
        ("h1", "5. Số liệu cần nhớ"),
        ("p", "Cả hai vòng đều chạy 9 thiết bị × 5 seed = 45 lần. Nêu số thì nói rõ là vòng nào. Slide 2 nói sáu tiêu chí, Slide 12 "
              "nói bảy mục, vì CK-RQ6 có hai phần (a) và (b)."),
        ("table", ["Mục", "Vòng 1", "Vòng 2"], NUMBERS, [4.0, 6.0, 6.0]),
        ("h1", "6. Câu hỏi có thể gặp"),
        ("p", f"Bộ đầy đủ {n_q} câu nằm ở tệp hỏi – đáp `_vong2`."),
        *[b for q, a in qa for b in (("keep", f"**H: {q}**"), ("p", f"Đ: {a}"))],
    ]


# =============================================================== hỏi – đáp
ROUNDS = [
    ["Thời điểm", "07/12/2026, tiêu chí chốt trước khi chạy", "26/12/2026, sau khi đã thấy kết quả vòng 1"],
    ["Kết quả", "3/7 mục, là kết quả theo tiêu chí chốt trước", "7/7 mục, ngưỡng không đổi, không phải kiểm chứng độc lập"],
    ["NR báo khi", "có từ k* gói nguồn mới trên 100 gói (k* = 2–7)", "có từ 50 gói nguồn mới trên 100 gói"],
    ["V4", "AE theo nhóm + AE tầng ra", "V4 v2: AE theo nhóm + điểm độ hiếm, lấy giá trị lớn nhất qua các nhóm"],
    ["CK3", "đo AE đơn lẻ; tấn công: đầu độc 1:1, khuếch đại ×9", "đo hệ V3; tấn công: S1, S2 (câu E12)"],
    ["Nằm ở", "Slide 3–12, mục 4.1–4.6 báo cáo", "Slide 13 và 20, mục 4.7 báo cáo; demo chạy bản này"],
]

TIPS = HD.TIPS[:2] + [
    "Nêu số thì nói rõ vòng nào. 3/7 là kết quả theo tiêu chí chốt trước; 7/7 là vòng 2, làm sau khi đã thấy kết quả.",
] + HD.TIPS[2:4] + [
    "Slide phụ lục 15–20 có bảng theo thiết bị, ablation n, so sánh cùng ngân sách MTD, CK3 đầy đủ và chi tiết vòng 2: mở ra "
    "khi bị hỏi sâu.",
]
TOP = ["A1", "A3", "A8", "C1", "C2", "C5", "C8", "D3", "E4", "G1"]

# Chỉ dẫn "Chỉ vào" theo số mục, bảng, slide của báo cáo và slide _vong2
REF = {
    "A1": "Slide 2, 13", "A2": "Slide 2, mục 2.4 báo cáo", "A3": "Slide 12, 13", "A5": "Bảng 4.1 báo cáo",
    "A6": "Bảng 4.4 báo cáo", "A7": "Mục 3.2, 4.1.5, 4.7.3 báo cáo",
    "B1": "Mục 3.2 báo cáo", "B2": "Mục 3.3 báo cáo", "B3": "Mục 3.4.1 báo cáo", "B4": "Mục 1.2 báo cáo",
    "B5": "Slide 7, mục 3.5.1 báo cáo",
    "C1": "Slide 3, Hình 3.1 báo cáo", "C2": "Slide 4, 13; mục 3.4.2, Bảng 4.16 báo cáo",
    "C3": "Mục 3.4.2, Bảng 4.16 báo cáo", "C4": "Slide 16, Bảng 4.5 báo cáo",
    "C5": "Slide 6, 13; Bảng 4.2, 4.3, 4.18 báo cáo", "C6": "Mục 4.1.5, 4.7.2 báo cáo", "C7": "Bảng 4.1 báo cáo",
    "C8": "Slide 13, mục 4.7.3 và Chương 6 báo cáo", "C10": "Slide 5, mục 3.4.3, Bảng 4.1 báo cáo",
    "C11": "Bảng 4.4 báo cáo", "C12": "Bảng 4.1 báo cáo", "C13": "Slide 15, Bảng 4.2 báo cáo",
    "C14": "Slide 6, Bảng 4.6, 4.17 báo cáo",
    "D1": "Slide 7, mục 3.5.1 báo cáo", "D2": "Mục 3.5.2 báo cáo", "D3": "Slide 8, Bảng 4.7, 4.17 báo cáo",
    "D4": "Mục 5.1 báo cáo", "D5": "Slide 17, Bảng 4.8 báo cáo", "D6": "Mục 3.5.2 báo cáo", "D7": "Mục 3.5.2, 5.1 báo cáo",
    "D9": "Mục 3.5.2 và Chương 6 báo cáo", "D10": "Bảng 3.2 báo cáo", "D11": "Bảng 4.15 báo cáo",
    "D12": "Bảng 4.7, mục 4.7.2 báo cáo",
    "E1": "Slide 10, mục 3.6 báo cáo", "E2": "Bảng 4.11, 4.17 báo cáo", "E3": "Mục 4.3.2 báo cáo",
    "E4": "Slide 10, Bảng 4.9, 4.10 báo cáo", "E5": "Mục 3.6 báo cáo", "E6": "Mục 5.2, Bảng 4.19 báo cáo",
    "E8": "Bảng 4.10, 4.19 báo cáo", "E9": "Mục 5.2 báo cáo", "E11": "Bảng 4.11 báo cáo",
    "F2": "Mục 3.7.1 báo cáo", "F3": "Slide 7, 9, 11", "F4": "Mục 4.4 báo cáo",
    "G1": "Chương 6 báo cáo", "G3": "Slide 14, mục 7.2 báo cáo", "G5": "Mục 5.3 báo cáo",
}

# Câu phải sửa nội dung. Khóa: q = câu hỏi, short = trả lời, more = thay toàn bộ chi tiết, add = thêm chi tiết vào cuối
FIX = {
    "A1": dict(more=[
        "Giữa kỳ: recall gafgyt/tcp và udp chỉ 0,42–0,47, TPR toàn cục 0,82; đạt 1/6 tiêu chí (chỉ tiêu chí edge).",
        "Cuối kỳ: 3 hướng CK1, CK2, CK3 + nâng cấp hệ thống demo 4 tầng; theo 7 mục tiêu chí chốt trước, đạt 3/7.",
        "Sau khi có kết quả, em làm thêm vòng 2 để sửa 4 mục chưa đạt, ngưỡng không đổi: đạt 7/7, báo cáo riêng (xem A8)."]),
    "A2": dict(more=[
        "Hai phát hiện về phương pháp: phép shuffle suy ra từ ví dụ của bài báo suy biến khi lặp lại (cho ASR = 0 giả); "
        "macro-F1 phía client che model FedAvg hỏng.",
        "Vòng 2: NR báo theo đa số đưa FPR của V3 về 0,0016 mà recall tcp/udp vẫn 1,00; V4 v2 bắt được tcp/udp mà không cần NR.",
        "Hệ thống 4 tầng nâng cấp: gói V3 có SHA-256, API /api/emulation, dashboard mạng giả lập; 111 test tự động."]),
    "A3": dict(
        short="Dạ không ạ. Tiêu chí được chốt trước và khá chặt, em báo cáo nguyên trạng thay vì nới sau khi thấy kết quả. "
              "CK-RQ1 trượt chỉ vì FPR 0,0060 so với ngưỡng 0,005, còn recall đạt ở cả 9/9 thiết bị. Các mục trượt còn lại chỉ ra "
              "chỗ phải sửa: V4 không thấy được gói hiếm, macro-F1 của AE đơn lẻ dao động theo seed, và hai kiểu tấn công không "
              "làm FedAvg giảm nên chưa so sánh được các cách gộp. Vòng 2 sửa những chỗ đó, giữ nguyên ngưỡng, và đạt 7/7.",
        more=["Sáu tiêu chí nhưng tính thành bảy mục, vì CK-RQ6 có hai phần (a) và (b), chấm riêng.",
              "Đạt: CK-RQ2 (V3 > V1, p = 0,002), CK-RQ3 (chi phí edge), CK-RQ5 (MTD lai V3).",
              "Không đạt: CK-RQ1 (FPR), CK-RQ4 (V4 không hơn V1, p = 0,63), CK-RQ6(a) (FedAvg kém tập trung 0,074), CK-RQ6(b).",
              "Giữa kỳ đạt 1/6, cuối kỳ đạt 3/7 theo tiêu chí chốt trước. Sửa tiêu chí sau khi thấy kết quả là p-hacking, làm kết "
              "quả mất giá trị.",
              "Vòng 2 không thay thế con số 3/7, vì phương pháp được sửa sau khi đã thấy kết quả (xem A8)."]),
    "A4": dict(add=[
        "Quy trình vòng 2 cũng được cố định trước: file lưu lúc 18:58:21 ngày 26/12, lượt chạy chính thức đầu tiên bắt đầu lúc "
        "18:58:59; SHA-256 5469b23b…05ffb2 (tailieu/docs/quy_trinh_vong2.md). Em cũng chưa commit nó trước khi chạy, nên đây vẫn "
        "là dấu thời gian tự ghi."]),
    "A6": dict(more=[
        "V3 > V1 fp32: p = 0,0039 (Holm 0,035).",
        "Vòng 2 có 3 phép so sánh: V3 với V1 int8, V3 với V1 fp32, V4 v2 với V1 fp32; p sau Holm đều là 0,0059.",
        "CK2, CK3 là phân tích mô tả với KTC 95% (CK2 dùng KTC Wilson cho tỉ lệ)."]),
    "A7": dict(
        short="Benign của mỗi thiết bị chia theo thời gian thành train, opt, test, có vùng đệm 500 dòng và xóa dòng test trùng "
              "train. Scaler chỉ fit trên train; mọi ngưỡng gồm tr*, ws*, k* và số bước xác nhận của MTD đều chọn chỉ trên "
              "benign. Không dùng dữ liệu tấn công để chọn bất kỳ tham số nào của bộ phát hiện.",
        add=["Vòng 2: k = 50 là quy tắc đa số cố định; V4 v2 chọn chỉ bằng benign train và opt, seed 999. Riêng hai kiểu tấn công "
             "S1, S2 của CK3 được chọn khi chạy thử FedAvg trên test với seed 998 và 999; báo cáo có ghi rõ."]),
    "C2": dict(
        short="Mỗi gói bật cờ nguồn mới nếu H_L0.01_weight < 1,5. NR đếm số cờ trong 100 gói gần nhất và cảnh báo khi số đếm đạt "
              "ngưỡng k. Vòng 1, k* chọn trên benign: số đếm lớn nhất trên tập opt cộng 1, ra từ 2 đến 7. Vòng 2, k = 50 cho mọi "
              "thiết bị, tức là ít nhất một nửa số gói phải đến từ nguồn mới. V3 cảnh báo khi V1 int8 hoặc NR cảnh báo.",
        more=["k* vòng 1 (seed 42) cao nhất ở Ecobee (7) vì benign của nó có 2,6% gói nguồn mới.",
              "Gói triển khai và dashboard hiện dùng k = 50.",
              "Trên edge: một bộ đệm vòng 100 byte (nén được 100 bit) và một bộ đếm; mỗi gói 1 phép so sánh, 1 cộng, 1 trừ."]),
    "C3": dict(
        short="Gói đầu tiên từ một IP có weight xấp xỉ 1, gói thứ hai xấp xỉ 2, nên 1,5 là điểm giữa; em chọn theo ý nghĩa của đặc "
              "trưng, không dò trên dữ liệu test. n = 100 em chốt trước khi chạy; các giá trị 20, 50, 200, 500 chỉ chạy để báo cáo "
              "độ nhạy. Vòng 2 giữ nguyên cả hai.",
        more=["Ngưỡng đếm k = 50 của vòng 2 là n/2: báo khi đa số gói trong cửa sổ đến từ nguồn mới, cùng nguyên tắc bỏ phiếu đa số "
              "với cửa sổ ws* của AE."]),
    "C4": dict(
        short="Đúng là với n = 20, FPR 0,0019 và macro-F1 0,998, sẽ đạt tiêu chí. Nhưng n đã chốt trước; chọn lại n sau khi nhìn kết "
              "quả test là tối ưu trên tập test. Vì vậy vòng 2 em vẫn giữ n = 100 và chỉ đổi quy tắc báo sang đa số, k = n/2, "
              "không có tham số phải dò; FPR còn 0,0016. Quy tắc này vẫn được nghĩ ra sau khi thấy kết quả vòng 1, nên em báo cáo "
              "riêng."),
    "C5": dict(
        q="Vì sao FPR của V3 ở vòng 1 vượt 0,005? Vòng 2 sửa thế nào?",
        short="Vòng 1, k* được chọn để FPR = 0 trên tập opt, nhưng đoạn benign test nằm sau theo thời gian và có những đợt nhiều "
              "nguồn mới dày hơn: trôi phân phối. Thiết bị nào benign rất ít nguồn mới thì k* nhỏ, chỉ 2 đến 4, nên nhạy với các "
              "đợt đó, và FPR lên 0,0060. Vòng 2, NR chỉ báo khi ít nhất 50 trên 100 gói đến từ nguồn mới. FPR còn 0,0016, bằng "
              "đúng V1 int8, và recall tcp/udp vẫn 1,00.",
        more=["Vòng 1: V1 int8 0,0016 → V3 0,0060. V3 vượt 0,005 ở 4 thiết bị: Samsung 0,0156 (riêng V1 đã 0,0104), Danmini "
              "0,0139, SH-1002 0,0097, Ennio 0,0081.",
              "Vòng 2: NR không thêm báo động giả nào trên test. Samsung vẫn 0,0104, do chính V1 int8.",
              "Cái giá của vòng 2: số gói tới lúc cảnh báo (trung vị) tăng từ 6 lên 53 với tcp và từ 8 lên 56 với udp.",
              "Mức tăng FPR ở vòng 1 có ý nghĩa trước hiệu chỉnh (p = 0,016), sau Holm p = 0,11."]),
    "C6": dict(
        short="Giữa kỳ em đã hậu kiểm: hạ ngưỡng xuống phân vị 75 thì bắt được, nhưng cần cửa sổ khoảng 1.400 mẫu và FPR lên khoảng "
              "0,02. NR bắt sau 6 đến 8 gói ở vòng 1, 53 đến 56 gói ở vòng 2, với chi phí gần như bằng 0.",
        more=["Số gói tới lúc cảnh báo (trung vị), gafgyt/tcp: V1 int8 239 (khi bắt được), V3 vòng 1 là 6, vòng 2 là 53. "
              "gafgyt/udp: 58, 8 và 56."]),
    "C7": dict(
        short="NR một mình chỉ có macro-F1 0,273, TPR 0,317, vì nó chỉ bắt flood giả mạo nguồn; 8 loại tấn công còn lại vẫn nhờ AE. "
              "Hai thành phần bổ sung cho nhau. NR là một quy tắc thống kê đơn giản; V3 là hệ lai giữa model và quy tắc. Bài học là "
              "tín hiệu đúng quan trọng hơn model to: ghép NR vào model nào cũng sửa được lỗi tcp/udp.",
        more=["Vòng 1: B0 + NR 0,998; IF + NR 0,963; V4 int8 + NR 0,799; V3 0,997.",
              "Vòng 2: V3 0,998; NR một mình vẫn 0,273, FPR bằng 0."]),
    "C8": dict(
        short="Có, theo hai cách. Một là không giả mạo nguồn; khi đó flood dễ truy vết và chặn theo IP, và trong dữ liệu, các flood "
              "không giả mạo nguồn như của Mirai đều bị AE bắt với recall gần 1. Hai là giữ gói nguồn mới dưới ngưỡng. Vòng 2 "
              "ngưỡng là 50%, nên cách này dễ hơn vòng 1, khi ngưỡng chỉ 2 đến 7%; đó là cái giá của việc giảm báo động giả. Em chưa "
              "thử trực tiếp một kẻ tấn công thích nghi, đây là hạn chế em đã ghi.",
        more=["Đánh đổi có chủ đích: NR buộc kẻ tấn công bỏ giả mạo nguồn, hoặc pha loãng flood bằng gói từ nguồn đã thấy.",
              "Dùng lại một nhóm nhỏ IP giả cũng qua được NR, vì các gói sau không còn là nguồn mới.",
              "Hướng sửa: k thích nghi theo từng thiết bị, thêm tín hiệu tốc độ khác như số cổng, kích thước gói."]),
    "C10": dict(
        q="V4 là gì và vì sao vòng 1 thất bại? Sao bảng ghi V4 0,620 mà tiêu chí ghi 0,717?",
        short="V4 là bản rút gọn của KitNET: chia 115 đặc trưng thành các nhóm tương quan không quá 10 đặc trưng, mỗi nhóm một AE "
              "nhỏ, thêm một AE ở tầng đầu ra; trung vị 2.222 tham số, khoảng 28% của V1. CK-RQ4 so bản fp32 với fp32: V4 0,717 với "
              "V1 0,689, p = 0,63, không có ý nghĩa. Bản int8 thì V4 chỉ 0,620, kém V1 int8 0,717. Recall tcp/udp của V4 vẫn chỉ "
              "0,44 đến 0,56, nên chỉ đổi kiến trúc thì chưa sửa được lỗi. Vòng 2 em sửa cách chấm điểm (xem C15)."),
    "C11": dict(add=["Vòng 2 không kiểm định lại với IF; macro-F1 của V3 là 0,998."]),
    "C14": dict(add=[
        "Đo lại với bản vòng 2: NR thêm 0,41 µs (6,88 lên 7,29 µs), cả đường đi của V3 khoảng 44 µs. Lần đo này máy còn một tiến "
        "trình khác chạy (CPU 10–26%), nên em không so chênh lệch nhỏ giữa hai vòng."]),
    "D3": dict(add=[
        "Vòng 2: lai V3 giữ ASR không quá 0,003 ở cả 4 cấu hình; lộ diện 8,7–9,9, so với 19,6–85,7 của lai V1."]),
    "D6": dict(more=["Kẻ tấn công này né V1. Kẻ tấn công né được V3 thì em chưa mô phỏng (xem C8)."]),
    "D7": dict(add=["Vòng 2, vẫn với kẻ tấn công né tránh: chỉ shuffle 0,890, chỉ diversity 0,000, kết hợp 0,000."]),
    "D12": dict(
        short="Vòng 1, event V3 có 12,0 lần MTD trên 100 bước, trong đó 3,1 lần trên VM sạch. Vòng 2, NR ít báo nhầm hơn nên còn "
              "10,8 lần, trong đó 1,9 lần trên VM sạch. Với lai V3 T = 60, số lần lãng phí giảm từ 4,7 xuống 3,5, gồm cả phần luân "
              "phiên theo thời gian.",
        more=["Tổng số lần MTD của lai V3 T = 60: 13,5 ở vòng 1, 12,3 ở vòng 2 (kẻ tấn công né tránh).",
              "Số bước xác nhận và cooldown 5 bước giữ cho MTD không bị kích hoạt liên tục."]),
    "E1": dict(add=["Vòng 2 chạy lại 45 lần với hai kiểu tấn công mới S1, S2 và đo hệ V3 tại client (xem E12)."]),
    "E2": dict(add=[
        "Vòng 2, đo hệ V3 tại client thì khoảng cách gần như hết: 0,9981 so với 0,9989. Chỉ tính AE đơn lẻ thì vẫn kém 0,026, sát "
        "ngưỡng 0,03.",
        "AE đơn lẻ ở vòng 2 được huấn luyện lại với dòng số ngẫu nhiên khác nên không trùng số vòng 1 (0,748 so với 0,701)."]),
    "E4": dict(add=[
        "Vì kiểu này không làm macro-F1 của FedAvg giảm nên không so sánh được các cách gộp; vòng 2 em thử hai kiểu khác (xem E12)."]),
    "E6": dict(more=[
        "Vòng 2, đo hệ V3 thì khi không có tấn công, ba cách gộp gần như bằng nhau (đều 0,998), vì NR bắt hộ phần tcp/udp mà AE bỏ "
        "sót."]),
    "E8": dict(more=[
        "Vòng 2 em dùng kiểu mạnh hơn (S1): client độc hại trộn toàn bộ lưu lượng tấn công của nó, nên chiếm trọng số lớn trong "
        "FedAvg. Khi đó FedAvg giảm 0,073."]),
    "E11": dict(
        short="Model học liên kết là AE thuần, chưa ghép NR, mà Ennio, SimpleHome 1002 và 1003 chính là các thiết bị AE bỏ sót flood "
              "tcp/udp. Ở mức cửa sổ, mỗi cửa sổ tấn công bị bỏ sót bị tính là benign sai, nên F1 của lớp benign sụp và kéo macro-F1 "
              "xuống. Vòng 2 em ghép NR vào AE liên kết ngay tại client, và Ennio đạt 1,000 ở cả ba cách gộp."),
    "F2": dict(more=[
        "Khối NR: chỉ số cột, ngưỡng gốc 1,5, n, k; kiểm tra cột trong [0, 115), n ≥ 1, 1 ≤ k ≤ n.",
        "Gói đang triển khai là bản vòng 2: n = 100, k = 50."]),
    "F3": dict(
        short="Demo phát lại dữ liệu test thật của N-BaIoT qua backend thật, với gói V3 của vòng 2: flood tcp của Ennio có "
              "1.947/2.000 cửa sổ cảnh báo, đều do NR; benign của Ennio 0 cửa sổ. Nếu server không chạy, em chiếu ảnh dashboard ở "
              "Slide 7 và 11, số trong ảnh trùng với demo; số liệu trong báo cáo giữ nguyên.",
        more=["53 cửa sổ đầu chưa báo vì NR phải thấy đủ 50 gói nguồn mới. Vòng 1, k* của Ennio là 4 nên ra 1.994/2.000.",
              "Mô phỏng trong demo: với V1 kẻ tấn công chiếm V8 ở bước 198 dù có 27 lần MTD (24 do cảnh báo); với V3 V8 được giữ "
              "suốt 400 bước, 58 lần MTD (51 do cảnh báo). Hình ở Slide 9 là lượt chạy vòng 1 nên ghi 57.",
              "Khung «Kết quả thực nghiệm» ở cuối dashboard có bảng của cả hai vòng, kèm ghi chú vòng 1 đạt 3/7 và vòng 2 đạt 7/7."]),
    "F4": dict(
        short="Có 111 test tự động, gồm 93 test phần AI và 18 test backend, đều qua. Phần mới kiểm tra NR bắt flood và im lặng với "
              "benign, k* đúng định nghĩa, 3 cách gộp FL, mô phỏng MTD (kẻ tấn công né tránh lọt qua V1, shuffle giữ đồ thị đẳng "
              "cấu) và backend từ chối khối NR sai.",
        more=["Vòng 2 thêm test cho V4 v2 (bắt được giá trị hiếm mà AE tái tạo tốt), cho S1, S2 (S2 lừa được FedAvg nhưng không lừa "
              "được median), và phần huấn luyện bằng NumPy cho kết quả khớp Keras."]),
    "G3": dict(
        short="Trước hết là kiểm chứng vòng 2 trên thiết bị và dữ liệu mới, với tiêu chí chốt trước. Sau đó: chọn k thích nghi theo "
              "từng thiết bị để NR báo sớm hơn mà không tăng FPR; thêm tín hiệu tốc độ khác như số cổng, kích thước gói; đo trên ARM "
              "thật, cả phần trích đặc trưng; chạy MTD trên testbed ảo hóa với gói tin thật; và với học liên kết thì thêm "
              "differential privacy, giám sát val loss, thử kẻ tấn công biết trước cách gộp."),
}

# Câu mới của vòng 2, thêm vào cuối phần tương ứng
NEW = {
    "A": [("A8", 3, "Vòng 2 đạt 7/7, vậy có phải em chỉnh cho đến khi đạt không?",
           "Dạ, vòng 2 được thiết kế sau khi em đã thấy kết quả vòng 1 trên cùng tập test, nên đó không phải kiểm chứng độc lập; "
           "theo tiêu chí chốt trước, kết quả của đề tài vẫn là 3/7. Em giữ nguyên cả bảy ngưỡng, sửa theo nguyên nhân của từng "
           "mục, viết quy trình trước, và mỗi ma trận chỉ chạy một lần trên 5 seed chính thức. Riêng hai kiểu tấn công của CK3, em "
           "có chạy thử trên test trước khi chọn. Muốn khẳng định chắc chắn thì phải chạy lại trên thiết bị và dữ liệu mới.",
           ["Không chọn trên test: k = 50 là quy tắc đa số; V4 v2 chọn trong 9 phương án chỉ bằng benign, seed 999.",
            "Có chọn trên test: hai kiểu tấn công S1, S2, khi chạy thử FedAvg với seed 998 và 999. Median, trimmed-mean và V4 v2 "
            "chưa chạy thử trên test.",
            "CK-RQ6 còn đổi đối tượng đo từ AE đơn lẻ sang hệ V3. Nếu chỉ tính AE đơn lẻ, mục (a) vẫn đạt nhưng sát ngưỡng (kém "
            "0,026 so với mức cho phép 0,03), mục (b) đạt nhờ median.",
            "Ba mục đã đạt ở vòng 1 (CK-RQ2, 3, 5) được đo lại với V3 mới và vẫn đạt."],
           "Slide 13, 20; mục 4.7.3 báo cáo")],
    "C": [("C15", 3, "V4 v2 khác V4 thế nào? Có phải NR trá hình không?",
           "V4 v2 giữ các AE nhỏ theo nhóm nhưng bỏ AE tầng ra. Mỗi nhóm cộng thêm điểm độ hiếm, tra từ bảng phân vị của benign "
           "train: giá trị càng hiếm gặp thì điểm càng cao. Điểm của gói là giá trị lớn nhất qua các nhóm. Macro-F1 tăng từ 0,717 "
           "lên 0,998 mà không ghép NR. Nhưng bảng độ hiếm có cả H_L0.01_weight, đặc trưng mà NR dùng, và em chưa tách riêng đóng "
           "góp của nó, nên em không khẳng định kiến trúc tự giải quyết được.",
           ["Khác NR: V4 v2 chấm từng gói trên cả 115 đặc trưng, không có bộ đếm nguồn mới riêng.",
            "Tách từng phần (ckr2_summary.csv): chỉ AE thì macro-F1 0,984, recall tcp/udp 0,978, FPR 0,013; chỉ độ hiếm thì 0,948, "
            "0,889 và 0,004; cả hai thì 0,998, 1,00 và 0,008. Riêng việc thay AE tầng ra bằng giá trị lớn nhất qua các nhóm đã "
            "giúp nhiều.",
            "Câu \"thiếu tín hiệu chứ không phải thiếu model\" ở Slide 5 nói về V4 vòng 1. V4 v2 cho thấy đổi cách chấm điểm cũng "
            "bổ sung được tín hiệu đó.",
            "Chọn trong 9 phương án chỉ bằng benign, seed 999: phương án này qua 23/27 phép thử, V4 vòng 1 qua 19/27.",
            "Trung vị 3.110 tham số, gồm cả bảng phân vị. Hơn V1 ở 8/9 thiết bị, thua ở Danmini (0,995 so với 0,998). FPR 0,0076, "
            "cao hơn V3.",
            "Chưa lượng tử hóa int8 và chưa đo trên edge, nên hệ thống demo vẫn dùng V3."],
           "Slide 13, 20; Bảng 4.16, 4.18 báo cáo")],
    "E": [("E12", 3, "S1, S2 là gì? Sao vòng 2 đổi kiểu tấn công và đổi cả đối tượng đo?",
           "Hai kiểu tấn công của vòng 1 không làm macro-F1 của FedAvg giảm, nên không so sánh được các cách gộp. S1: client độc hại "
           "trộn toàn bộ lưu lượng tấn công của nó vào dữ liệu train. S2: nó thay model chung bằng model luôn cho ra tâm cụm tấn "
           "công, để gói tấn công có MSE thấp. FedAvg giảm 0,073 và 0,297, còn median và trimmed-mean gần như không đổi. Em đo hệ V3 "
           "vì đó là bộ phát hiện chạy thật ở client, và vẫn báo cáo kèm AE đơn lẻ.",
           ["Đo hệ V3 làm CK-RQ6 dễ đạt hơn, vì NR bắt hộ tcp/udp ở cả FedAvg lẫn mốc tập trung.",
            "Chỉ tính AE đơn lẻ: FedAvg −0,251 (S1) và −0,082 (S2); median −0,014 và −0,011; trimmed-mean 0,000 và +0,041. Số +0,041 "
            "vượt 0,03, nên mục (b) đạt nhờ median.",
            "Trong 70 cặp thiết bị – loại tấn công của 8 client trung thực, FedAvg có 7 cặp (S1) và 26 cặp (S2) với recall dưới 0,95; "
            "median và trimmed-mean không có cặp nào.",
            "S2 dễ bị nhận ra: val loss tăng khoảng 35 nghìn lần. Em chưa thử tấn công thích ứng nhắm vào median và trimmed-mean.",
            "S1, S2 được chọn khi chạy thử FedAvg trên test với seed 998 và 999, trước khi cố định quy trình."],
           "Slide 13, 20; Bảng 4.16, 4.19 báo cáo")],
}


def sections() -> list[tuple[str, list[tuple]]]:
    """Bộ câu hỏi vòng 1 + phần sửa (FIX, REF) + câu mới (NEW)."""
    codes = {c for _, qs in HD.SECTIONS for c, *_ in qs}
    assert set(FIX) <= codes and set(REF) <= codes, "FIX/REF có mã câu không tồn tại"
    out = []
    for title, qs in HD.SECTIONS:
        new = []
        for code, lvl, q, short, more, ref in qs:
            f = FIX.get(code, {})
            new.append((code, lvl, f.get("q", q), f.get("short", short), f.get("more", more) + f.get("add", []),
                        REF.get(code, ref)))
        out.append((title, new + NEW.get(title[0], [])))
    return out


def qa_blocks() -> list[tuple]:
    secs = sections()
    name = {c: q for _, qs in secs for c, _, q, *_ in qs}
    B = [
        ("title", "HỎI – ĐÁP DỰ KIẾN KHI BẢO VỆ BÀI CUỐI KỲ – DT043-CK (BẢN VÒNG 2)"),
        ("sub", SV),
        ("p", "Đi cùng slide và báo cáo có đuôi `_vong2`; số liệu khớp `src/results/tables/`. Mỗi câu gồm phần **trả lời** để nói "
              "trong 15–30 giây và phần chi tiết khi thầy hỏi thêm. Mức độ: " + " · ".join(HD.STAR.values()) + "."),
        ("h1", "Cách trả lời"),
        ("ul", TIPS),
        ("h1", "Phân biệt hai vòng"),
        ("table", ["", "Vòng 1", "Vòng 2"], ROUNDS, [2.6, 6.7, 6.7]),
        ("h1", "10 câu dễ bị hỏi nhất"),
        ("ol", [f"**{c}** – {name[c]}" for c in TOP]),
    ]
    for title, qs in secs:
        B.append(("h1", title))
        for code, lvl, q, short, more, ref in qs:
            B += [("h2", f"{code}. {q}"), ("note", HD.STAR[lvl] + (f" · Chỉ vào: {ref}" if ref else "")),
                  ("p", f"**Trả lời:** {short}")]
            if more:
                B += [("keep", "Nếu hỏi thêm:"), ("ul", more)]
    return B


# =============================================================== xuất .md và .docx từ cùng nội dung
def write_md(blocks: list[tuple], path: Path) -> None:
    def cell(x):
        return str(x).replace("|", "\\|")

    L = []
    for kind, *a in blocks:
        if kind == "title":
            L += [f"# {a[0]}"]
        elif kind in ("h1", "h2"):
            L += [("## " if kind == "h1" else "### ") + a[0]]
        elif kind in ("sub", "p", "keep"):
            L += [a[0]]
        elif kind == "note":
            L += [f"*{a[0]}*"]
        elif kind == "ul":
            L += ["\n".join(f"- {x}" for x in a[0])]
        elif kind == "ol":
            i, part = 0, []
            for x in a[0]:
                if x.startswith("$ "):                        # lệnh: khối mã xen giữa hai mục
                    L += ["\n".join(part), f"```powershell\n{x[2:]}\n```"]
                    part = []
                else:
                    i += 1
                    part.append(f"{i}. {x}")
            L += ["\n".join(part)] if part else []
        elif kind == "table":
            cols, rows, _ = a
            L += ["\n".join(["| " + " | ".join(map(cell, r)) + " |" for r in [cols]] + ["|" + "---|" * len(cols)]
                            + ["| " + " | ".join(map(cell, r)) + " |" for r in rows])]
    path.write_text("\n\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("đã ghi", path.name)


SHORT_TABLE = 15      # bảng không quá ngần này hàng thì không cắt qua hai trang


def write_docx(blocks: list[tuple], path: Path, font: float) -> None:
    R = Report()

    def plain(x):
        return str(x).replace("`", "")

    for k, (kind, *a) in enumerate(blocks):
        if kind == "title":
            R.para(plain(a[0]), bold=True, size=15, align="center")
            R.doc.core_properties.title = a[0]
        elif kind == "sub":
            R.para(plain(a[0]), align="center")
        elif kind == "h1":
            R.h1(plain(a[0]))
        elif kind == "h2":
            R.h2(plain(a[0]))
        elif kind == "p":
            par = R.para(plain(a[0]))
            if k + 1 < len(blocks) and blocks[k + 1][0] == "table" and len(blocks[k + 1][2]) <= SHORT_TABLE:
                par.paragraph_format.keep_with_next = True    # lời dẫn đi liền bảng ngắn
        elif kind == "keep":                                  # dòng phải đi liền đoạn sau
            R.para(plain(a[0]), italic="**" not in a[0], justify=False).paragraph_format.keep_with_next = True
        elif kind == "note":
            R.para(plain(a[0]), italic=True, size=11, justify=False).paragraph_format.keep_with_next = True
        elif kind == "ul":
            R.bullets([plain(x) for x in a[0]])
        elif kind == "ol":
            i, wide = 0, sum(not x.startswith("$ ") for x in a[0]) >= 10
            for x in a[0]:
                if x.startswith("$ "):
                    R.code(x[2:])
                    R.doc.paragraphs[-1].paragraph_format.left_indent = Cm(0.9)
                    R.doc.paragraphs[-1].paragraph_format.space_after = Pt(4)
                else:
                    i += 1
                    R.numbered([plain(x)], start=i)
                    par = R.doc.paragraphs[-1]
                    par.alignment = WD_ALIGN_PARAGRAPH.LEFT   # có đường dẫn dài, căn đều sẽ giãn chữ
                    if wide:                                  # số mục có hai chữ số: chừa chỗ rộng hơn
                        fm = par.paragraph_format
                        fm.tab_stops.clear_all()
                        fm.left_indent, fm.first_line_indent = Cm(1.2), Cm(-0.9)
                        fm.tab_stops.add_tab_stop(Cm(1.2))
        elif kind == "table":
            cols, rows, widths = a
            t = R.table(pd.DataFrame([[plain(c) for c in r] for r in rows], columns=cols), font=font, col_widths_cm=widths)
            for i, row in enumerate(t.rows):                  # không cắt đôi hàng; lặp lại tiêu đề bảng ở trang sau
                pr = row._tr.get_or_add_trPr()
                pr.append(OxmlElement("w:cantSplit"))
                if i == 0:
                    pr.append(OxmlElement("w:tblHeader"))
                if len(rows) <= SHORT_TABLE and i < len(rows):                     # bảng ngắn: giữ trọn trên một trang
                    for c in row.cells:
                        c.paragraphs[0].paragraph_format.keep_with_next = True
    R.doc.core_properties.author = "Hoàng Thanh Trà"
    R.save(path)
    print("đã ghi", path.name)


def main() -> None:
    script, qa = script_blocks(), qa_blocks()
    write_md(script, DOCS / "KICH_BAN_THUYET_TRINH_CK_vong2.md")
    write_docx(script, DOCS / f"KichBanThuyetTrinh_CK_{TAIL}.docx", font=10)
    write_md(qa, DOCS / "HOI_DAP_CK_vong2.md")
    write_docx(qa, DOCS / f"HoiDap_CK_{TAIL}.docx", font=10)
    print("số câu hỏi:", sum(len(qs) for _, qs in sections()))


if __name__ == "__main__":
    main()
