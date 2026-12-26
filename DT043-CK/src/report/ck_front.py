"""Báo cáo cuối kỳ – phần đầu theo mẫu báo cáo học phần của Khoa CNTT (HCMUNRE).

Bìa chính (có viền trang + logo) · bìa phụ · Lời cảm ơn · Lời cam đoan · Nhận xét · Mục lục · Lời mở đầu.
Bìa nằm ở section 1 (không đánh số trang), phần đầu ở section 2 (số La Mã), nội dung ở section 3 (số 1, 2, 3…).
"""
from __future__ import annotations

from pathlib import Path

from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from docx_helpers import Report

HERE = Path(__file__).resolve().parent
LOGO = HERE / "assets" / "logo_hcmunre.png"

TRUONG = "TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG TP.HCM"
KHOA = "KHOA: CÔNG NGHỆ THÔNG TIN"
HOC_PHAN = "AN TOÀN VÀ BẢO MẬT HỆ THỐNG THÔNG TIN"
DE_TAI = "PHÁT HIỆN BOTNET IoT TẠI EDGE VÀ MOVING TARGET DEFENCE LAI VÒNG KÍN"
GVHD = "ThS. Phạm Trọng Huynh"
SV = "Hoàng Thanh Trà"
MSSV = "1150080120"
LOP = "11_ĐH_CNPM2"
KHOA_HOC = "2022 – 2026"
NOI_NGAY = "TP. Hồ Chí Minh, tháng 12 năm 2026"
GITHUB = "https://github.com/thtra04/LAB_AT_BMHTTT (thư mục DT043-CK)"


# ------------------------------------------------------------------ tiện ích
def _p(R: Report, text="", bold=False, size=None, align=None, italic=False, indent_cm=None, after=None):
    p = R.doc.add_paragraph()
    if text:
        r = p.add_run(text)
        r.bold, r.italic = bold, italic
        if size:
            r.font.size = Pt(size)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == "justify":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent_cm is not None:
        p.paragraph_format.left_indent = Cm(indent_cm)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def _title(R: Report, text: str):
    """Tiêu đề phần đầu (LỜI CẢM ƠN…): chữ thường đậm 16, căn giữa – không vào mục lục, như mẫu."""
    p = _p(R, text, bold=True, size=16, align="center", after=12)
    return p


def _body(R: Report, text: str):
    p = _p(R, text, align="justify")
    p.paragraph_format.first_line_indent = Cm(1.0)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    return p


def _page_break(R: Report):
    R.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def _page_border(section):
    """Viền đôi (thinThickSmallGap) chỉ ở trang đầu của section – giống bìa mẫu."""
    sp = section._sectPr
    b = OxmlElement("w:pgBorders")
    b.set(qn("w:display"), "firstPage")
    for side, space in (("top", "1"), ("left", "4"), ("bottom", "1"), ("right", "4")):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "thinThickSmallGap")
        e.set(qn("w:sz"), "18")
        e.set(qn("w:space"), space)
        e.set(qn("w:color"), "auto")
        b.append(e)
    # pgBorders phải đứng sau pgMar/paperSrc và trước cols
    anchor = sp.find(qn("w:cols"))
    if anchor is not None:
        anchor.addprevious(b)
    else:
        sp.append(b)


def _page_num_format(section, fmt: str | None, start: int | None):
    sp = section._sectPr
    old = sp.find(qn("w:pgNumType"))
    if old is not None:
        sp.remove(old)
    e = OxmlElement("w:pgNumType")
    if fmt:
        e.set(qn("w:fmt"), fmt)
    if start is not None:
        e.set(qn("w:start"), str(start))
    anchor = sp.find(qn("w:cols"))
    if anchor is not None:
        anchor.addprevious(e)
    else:
        sp.append(e)


def _footer(R: Report, section, with_number: bool):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    if with_number:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        R._field(p, "PAGE")


# ------------------------------------------------------------------ bìa
def _cover_page(R: Report):
    _p(R, TRUONG, bold=True, size=16, align="center")
    _p(R, KHOA, bold=True, size=14, align="center")
    _p(R, "")
    if LOGO.exists():
        R.doc.add_picture(str(LOGO), width=Cm(3.6))
        R.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for _ in range(3):
        _p(R, "")
    _p(R, "BÁO CÁO HỌC PHẦN", bold=True, size=16, align="center")
    _p(R, HOC_PHAN, bold=True, size=16, align="center")
    _p(R, "")
    _p(R, "ĐỀ TÀI DT043 – BÁO CÁO CUỐI KỲ", bold=True, size=14, align="center")
    _p(R, DE_TAI, bold=True, size=16, align="center")
    for _ in range(3):
        _p(R, "")
    for line in (f"Giảng viên hướng dẫn: {GVHD}", f"Sinh viên thực hiện: {SV}", f"Mã số sinh viên: {MSSV}",
                 f"Lớp: {LOP}", f"Khoá: {KHOA_HOC}"):
        _p(R, line, size=14, indent_cm=3.5)
    for _ in range(4):
        _p(R, "")
    _p(R, NOI_NGAY, bold=True, align="center")


def front_matter(R: Report):
    """Bìa + phần đầu. Trả về phần tử cuối của phần đầu (mốc để sắp xếp lại nội dung phía sau)."""
    # ---- section 1: bìa chính (viền trang, không số trang)
    _cover_page(R)
    R.doc.add_section(WD_SECTION.NEW_PAGE)
    _page_border(R.doc.sections[0])   # sectPr của bìa (bản sao nằm trong đoạn cuối bìa)

    # ---- section 2: bìa phụ, lời cảm ơn, cam đoan, nhận xét, mục lục, lời mở đầu (số La Mã)
    _cover_page(R)
    _page_break(R)

    _title(R, "LỜI CẢM ƠN")
    for t in (
        f"Trước tiên, em xin bày tỏ lòng biết ơn sâu sắc đến Thầy {GVHD}, giảng viên hướng dẫn học phần An toàn và Bảo "
        "mật Hệ thống thông tin, người đã tận tình giảng dạy, định hướng và góp ý cho em trong suốt quá trình thực hiện các "
        "bài lab cũng như đề tài giữa kỳ và cuối kỳ.",
        "Em cũng xin gửi lời cảm ơn chân thành đến Khoa Công nghệ thông tin, Trường Đại học Tài nguyên và Môi trường "
        "TP.HCM đã tạo điều kiện về môi trường học tập, nghiên cứu và thực hành để em có thể hoàn thành đề tài này.",
        "Em xin cảm ơn các tác giả của bộ dữ liệu N-BaIoT và của các bài báo được sử dụng trong đề tài đã công bố công "
        "khai dữ liệu và phương pháp, giúp việc tái lập và mở rộng kết quả trở nên khả thi.",
        "Bên cạnh đó, em xin cảm ơn gia đình và bạn bè đã luôn động viên, hỗ trợ em trong suốt quá trình học tập.",
        "Dù đã cố gắng hoàn thiện đề tài, do thời gian và kinh nghiệm còn hạn chế nên báo cáo khó tránh khỏi thiếu sót. "
        "Em rất mong nhận được ý kiến đóng góp của quý Thầy Cô để đề tài được hoàn thiện hơn.",
        "Em xin chân thành cảm ơn!",
    ):
        _body(R, t)
    _p(R, "")
    _p(R, NOI_NGAY, italic=True, align="right")
    _p(R, "Sinh viên thực hiện", bold=True, align="right")
    _p(R, "")
    _p(R, "")
    _p(R, SV, bold=True, align="right")
    _page_break(R)

    _title(R, "LỜI CAM ĐOAN")
    for t in (
        "Em xin cam đoan đề tài “Phát hiện botnet IoT tại edge và Moving Target Defence lai vòng kín” (DT043 – bài cuối "
        f"kỳ) là kết quả do chính em, {SV}, sinh viên lớp {LOP}, Khoa Công nghệ thông tin, Trường Đại học Tài nguyên và Môi "
        f"trường TP.HCM, thực hiện dưới sự hướng dẫn của {GVHD}.",
        "Các số liệu và kết quả trong báo cáo được sinh ra từ mã nguồn của đề tài, chạy trên bộ dữ liệu công khai N-BaIoT; "
        "toàn bộ mã nguồn, kết quả thô và hướng dẫn tái lập được lưu tại " + GITHUB + ". Các tiêu chí thành công được chốt "
        "trước khi chạy thí nghiệm và được báo cáo nguyên trạng, kể cả những tiêu chí không đạt.",
        "Những nội dung, phương pháp và số liệu kế thừa từ các công trình khác đều được ghi rõ nguồn trong phần tài liệu "
        "tham khảo. Em xin hoàn toàn chịu trách nhiệm trước Khoa và Nhà trường về lời cam đoan này.",
    ):
        _body(R, t)
    _p(R, "")
    _p(R, NOI_NGAY, italic=True, align="right")
    _p(R, "Sinh viên thực hiện", bold=True, align="right")
    _p(R, "")
    _p(R, "")
    _p(R, SV, bold=True, align="right")
    _page_break(R)

    _title(R, "NHẬN XÉT CỦA GIẢNG VIÊN")
    for _ in range(22):
        p = _p(R, "." * 120, size=13)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(0)
    _p(R, "")
    _p(R, NOI_NGAY, italic=True, align="right")
    _p(R, "Giảng viên hướng dẫn", bold=True, align="right")
    _page_break(R)

    _title(R, "MỤC LỤC")
    R.toc()
    _page_break(R)

    _title(R, "LỜI MỞ ĐẦU")
    for t in (
        "Các thiết bị Internet of Things (IoT) như camera, chuông cửa hay máy theo dõi trẻ em ngày càng phổ biến nhưng "
        "thường dùng mật khẩu mặc định, ít được cập nhật và có tài nguyên hạn chế. Đây là lý do các botnet như Mirai và "
        "BASHLITE có thể chiếm hàng loạt thiết bị để thực hiện tấn công từ chối dịch vụ. Bảo vệ mạng IoT vì vậy cần vừa phát "
        "hiện sớm hành vi bất thường ngay tại gateway (edge), vừa chủ động gây khó cho kẻ tấn công đang di chuyển trong mạng.",
        "Đề tài DT043 kết hợp hai hướng đó. Ở bài giữa kỳ, em xây dựng bộ phát hiện bất thường bằng autoencoder cho từng "
        "thiết bị trên bộ dữ liệu N-BaIoT, thu nhỏ và lượng tử hóa model để chạy ở edge, đồng thời tái lập mô hình đánh giá "
        "Moving Target Defence (MTD) 3 lớp THARM của bài báo chính (Masud et al., 2025). Bài giữa kỳ để lại ba lỗ hổng: bộ "
        "phát hiện bỏ sót flood tcp/udp của BASHLITE, MTD chưa được kích hoạt bởi bộ phát hiện thật (chưa có vòng kín), và "
        "model vẫn phải huấn luyện tập trung.",
        "Bài cuối kỳ giải quyết lần lượt ba lỗ hổng trên qua ba hướng: CK1 – thêm bộ đếm độ mới nguồn để bắt flood giả mạo "
        "nguồn; CK2 – MTD lai vòng kín trên mạng giả lập theo đúng topology của bài báo chính; CK3 – học liên kết thay cho "
        "huấn luyện tập trung, có so sánh các phép gộp chống đầu độc. Mọi tiêu chí thành công được chốt trước khi chạy và "
        "được báo cáo nguyên trạng.",
        "Báo cáo gồm 7 chương. Chương 1 giới thiệu bối cảnh, các bài báo nền và khoảng trống nghiên cứu sau giữa kỳ. "
        "Chương 2 nêu mục tiêu, phạm vi, câu hỏi nghiên cứu và đóng góp. Chương 3 trình bày dữ liệu và phương pháp của CK1, "
        "CK2, CK3 cùng hệ thống demo. Chương 4 trình bày kết quả thực nghiệm và đối chiếu với tiêu chí, với bài báo. "
        "Chương 5 thảo luận, Chương 6 nêu giới hạn của nghiên cứu và Chương 7 kết luận, đề xuất hướng phát triển. Cuối báo "
        "cáo là tài liệu tham khảo và phụ lục hướng dẫn tái lập.",
    ):
        _body(R, t)

    # ---- section 3: nội dung chính (số trang 1, 2, 3…)
    R.doc.add_section(WD_SECTION.NEW_PAGE)
    s1, s2, s3 = R.doc.sections[0], R.doc.sections[1], R.doc.sections[2]
    _footer(R, s1, with_number=False)
    _footer(R, s2, with_number=True)
    _page_num_format(s2, "lowerRoman", 1)
    _footer(R, s3, with_number=True)
    _page_num_format(s3, "decimal", 1)
    # mốc: đoạn văn chứa sectPr của section 2 (phần tử ngay trước nội dung chính)
    return R.doc.element.body[-2]
