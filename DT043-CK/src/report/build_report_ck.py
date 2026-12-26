"""Sinh báo cáo CUỐI KỲ (.docx) từ kết quả trong results/ – file MỚI, không đụng báo cáo giữa kỳ.

Chạy tại DT043-CK/src (sau 14–19, export_deck_ck.py):
    .venv\\Scripts\\python report/build_report_ck.py
    powershell -File report/finalize_word.ps1 ..\\tailieu\\bao_cao\\BaoCao_CK_DT043_1150080120_HoangThanhTra.docx
Đầu ra: ../tailieu/bao_cao/BaoCao_CK_DT043_1150080120_HoangThanhTra.docx (+ .pdf sau finalize_word)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from chapters_results import Results  # noqa: E402
from ck_end import appendix, ch6_system, ch7_conclusion  # noqa: E402
from ck_front import front_matter  # noqa: E402
from ck_intro import ch1_intro, ch2_recap  # noqa: E402
from ck_restructure import restructure  # noqa: E402
from ck_tracks import CK, ch3_ck1, ch4_ck2, ch5_ck3, ck3_posthoc  # noqa: E402
from docx_helpers import Report  # noqa: E402

OUT = ROOT.parent / "tailieu" / "bao_cao" / "BaoCao_CK_DT043_1150080120_HoangThanhTra.docx"
MIDTERM = ROOT.parent / "tailieu" / "giua_ky" / "BaoCao_DT043_1150080120_HoangThanhTra.docx"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if OUT.resolve() == MIDTERM.resolve():
        raise SystemExit("Không được ghi đè báo cáo giữa kỳ")
    D = json.loads((HERE / "deck_ck.json").read_text(encoding="utf-8"))
    R, G, X = Report(), Results(ROOT), CK(ROOT)
    start = front_matter(R)   # bìa trường, bìa phụ, cảm ơn, cam đoan, nhận xét, mục lục, lời mở đầu
    ch1_intro(R, G)
    ch2_recap(R, G, ROOT)
    ch3_ck1(R, X)
    ch4_ck2(R, X)
    ch5_ck3(R, X)
    ck3_posthoc(R, X)
    ch6_system(R, X, ROOT)
    ch7_conclusion(R, X, G)
    appendix(R, ROOT)
    # đoạn kết luận cuối cùng (cùng nguồn với slide kết luận)
    for p in R.doc.paragraphs:
        if p.text == "KẾT_LUẬN":
            p.text = ""
            R_conc = D["concl"]
            p.add_run(D["concl_report"] if "concl_report" in D else R_conc["say"])
            idx = p
            break
    else:
        idx = None
    if idx is not None:
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        idx.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        anchor = idx
        for title, items in (("Đã làm được:", D["concl"]["done"]), ("Hướng phát triển:", D["concl"]["limits"])):
            new = anchor.insert_paragraph_before("")   # chèn sau bằng cách tạo rồi di chuyển
            anchor._p.addnext(new._p)
            new.add_run(title).bold = True
            anchor = new
            for it in items:
                b = R.doc.add_paragraph(it, style="List Bullet")
                anchor._p.addnext(b._p)
                anchor = b
    restructure(R, start)     # xếp lại theo khung 7 chương của mẫu báo cáo học phần
    OUT.parent.mkdir(parents=True, exist_ok=True)
    R.save(OUT)
    print(f"Đã lưu {OUT} – {R.n_tab} bảng, {R.n_fig} hình")


if __name__ == "__main__":
    main()
