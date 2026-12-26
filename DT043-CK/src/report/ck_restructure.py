"""Sắp xếp lại nội dung báo cáo cuối kỳ theo khung báo cáo học phần của Khoa (mẫu 7 chương):

CHƯƠNG 1. GIỚI THIỆU · 2. MỤC TIÊU NGHIÊN CỨU · 3. DỮ LIỆU VÀ PHƯƠNG PHÁP · 4. KẾT QUẢ THỰC NGHIỆM ·
5. THẢO LUẬN · 6. GIỚI HẠN CỦA NGHIÊN CỨU · 7. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN · TÀI LIỆU THAM KHẢO · PHỤ LỤC

Nội dung vẫn được sinh bởi các hàm chương cũ (ck_intro / ck_tracks / ck_end); hàm `restructure` cắt thân văn bản
thành các khối theo tiêu đề cũ (Heading 1/2), rồi ghép lại theo thứ tự mới với tiêu đề và đánh số mới, đánh số lại
bảng/hình theo chương (Bảng 3.1, Hình 4.2…) và sửa các tham chiếu chéo trong văn bản.
"""
from __future__ import annotations

import re

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

from docx_helpers import Report

CAPTION_RE = re.compile(r"^(Bảng|Hình) (\d+)\. ")

# tham chiếu "mục x.y" cũ → mới (tham chiếu tới bảng/hình được sửa riêng)
SECTION_MAP = {
    "3.7": "4.1.3", "3.9": "4.1.5", "5.4": "4.3.2", "Chương 6": "mục 3.7",
}

INTRO_11 = [
    "Thiết bị IoT gia đình và văn phòng (camera IP, chuông cửa, máy theo dõi trẻ em, bộ điều nhiệt…) thường dùng mật "
    "khẩu mặc định, ít được vá lỗi và có tài nguyên tính toán hạn chế. Các họ botnet như Mirai và BASHLITE (Gafgyt) lợi "
    "dụng điểm yếu này: quét mạng, đăng nhập bằng mật khẩu mặc định, cài mã độc rồi dùng hàng loạt thiết bị bị chiếm để "
    "thực hiện tấn công từ chối dịch vụ phân tán (flood tcp, udp, syn, ack, http…).",
    "Phát hiện dựa trên chữ ký khó theo kịp các biến thể mã độc mới. Hướng phát hiện bất thường học hành vi lưu lượng "
    "**lành tính** của từng thiết bị và cảnh báo khi lưu lượng lệch khỏi hành vi đó, nên không cần mẫu tấn công khi "
    "huấn luyện. Bộ dữ liệu N-BaIoT cùng phương pháp autoencoder (AE) riêng cho từng thiết bị của Meidan et al. (2018) là "
    "mốc tham chiếu phổ biến cho hướng này.",
    "Đặt bộ phát hiện ngay tại gateway (edge) giúp phản ứng sớm, không phải gửi lưu lượng thô lên máy chủ và giữ dữ liệu "
    "trong mạng cục bộ; đổi lại gateway có CPU và bộ nhớ hạn chế, nên model phải nhỏ, được lượng tử hóa và chi phí suy "
    "luận phải được đo cụ thể.",
]
INTRO_12 = [
    "Phòng thủ tĩnh cho kẻ tấn công nhiều thời gian để trinh sát và chuẩn bị. Moving Target Defence (MTD) chủ động thay "
    "đổi bề mặt tấn công của hệ thống để thông tin kẻ tấn công thu thập được nhanh chóng mất giá trị. Ba nhóm kỹ thuật "
    "thường gặp là **shuffle** (đổi vị trí, địa chỉ hoặc host của dịch vụ), **diversity** (thay biến thể hệ điều hành, "
    "dịch vụ) và **redundancy** (nhân bản dịch vụ).",
    "Mỗi lần MTD đều có chi phí (thời gian gián đoạn, tài nguyên), nên câu hỏi quan trọng là **khi nào** kích hoạt: theo "
    "chu kỳ thời gian (time-based), theo sự kiện do bộ phát hiện báo (event-based) hoặc kết hợp cả hai (lai). Hiệu quả "
    "của MTD thường được đánh giá trên mô hình an ninh dạng đồ thị tấn công (HARM và các biến thể) bằng các chỉ số như "
    "rủi ro và xác suất tấn công thành công. Kích hoạt theo sự kiện chỉ có ý nghĩa khi bộ phát hiện đủ tốt – đó là điểm "
    "nối giữa hai phần của đề tài.",
]
GOAL_21 = (
    "Đề tài hướng tới một cơ chế phòng thủ hai lớp cho mạng IoT tại edge: (1) bộ phát hiện bất thường nhẹ chạy trên "
    "gateway và (2) MTD được kích hoạt bởi chính bộ phát hiện đó. Bài cuối kỳ khắc phục ba lỗ hổng của bài giữa kỳ (mục "
    "1.4) với các mục tiêu cụ thể sau:"
)
SCOPE_22 = [
    ("Đối tượng nghiên cứu:", [
        "Lưu lượng mạng của thiết bị IoT lành tính và bị nhiễm botnet Mirai, BASHLITE (bộ dữ liệu N-BaIoT).",
        "Bộ phát hiện bất thường dựa trên autoencoder chạy ở edge và bộ đếm độ mới nguồn (NR).",
        "Các kỹ thuật MTD shuffle, diversity trên mô hình đồ thị tấn công THARM của bài báo chính.",
        "Học liên kết (FedAvg) và các phép gộp chống đầu độc (median, trimmed-mean).",
    ]),
    ("Phạm vi nghiên cứu:", [
        "9 thiết bị và 10 loại tấn công của N-BaIoT; mỗi thí nghiệm lặp lại với 5 seed.",
        "Mạng giả lập 8 VM theo topology, CVE và xác suất của bài báo chính; mô phỏng trong bộ nhớ.",
        "9 client học liên kết mô phỏng tuần tự, tối đa 1 client độc hại.",
        "Chi phí edge đo trên profile giả lập (1 luồng, ghim 1 lõi CPU) của máy cá nhân.",
    ]),
]
FLOW_31 = (
    "Đề tài kế thừa nguyên quy trình dữ liệu và các model của bài giữa kỳ (mục 3.2, 3.3), rồi triển khai ba hướng nâng "
    "cấp nối tiếp nhau: CK1 (mục 3.4) sửa bộ phát hiện để bắt flood giả mạo nguồn, tạo ra biến thể V3; CK2 (mục 3.5) đặt "
    "bộ phát hiện vào mạng giả lập theo topology của bài báo chính để kích hoạt MTD theo vòng kín; CK3 (mục 3.6) thay huấn "
    "luyện tập trung bằng học liên kết. Kết quả được đóng gói vào hệ thống demo 4 tầng (mục 3.7). Các tiêu chí thành công "
    "đã được chốt trước khi chạy (mục 2.3); kết quả ở Chương 4 và được đối chiếu với tiêu chí ở mục 4.5."
)


def _ptext(el) -> str:
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def _style(el) -> str | None:
    ps = el.find(qn("w:pPr") + "/" + qn("w:pStyle"))
    return ps.get(qn("w:val")) if ps is not None else None


def restructure(R: Report, start_el) -> None:
    body = R.doc.element.body
    sentinel = body[-1]                       # sectPr cuối (section nội dung)
    region = []
    el = start_el.getnext()
    while el is not None and el is not sentinel:
        region.append(el)
        el = el.getnext()

    # ---- cắt thành khối theo Heading 1/2 cũ
    blocks: dict[str, list] = {}
    order: list[str] = []
    key = "_pre"
    blocks[key] = []
    for e in region:
        if e.tag == qn("w:p") and _style(e) in ("Heading1", "Heading2"):
            key = _ptext(e).strip()
            blocks[key] = []
            order.append(key)
            continue
        blocks[key].append(e)
    for e in region:
        body.remove(e)

    def drop(prefix: str) -> None:
        """Bỏ tiêu đề chương cũ; phần nội dung (nếu có) phải rỗng."""
        rest = [e for e in take(prefix) if _ptext(e).strip() or e.find(".//" + qn("w:drawing")) is not None]
        if rest:
            raise RuntimeError(f"Khối '{prefix}' còn nội dung: {[_ptext(e)[:60] for e in rest]}")

    def take(prefix: str) -> list:
        ks = [k for k in order if k.startswith(prefix)]
        if len(ks) != 1:
            raise KeyError(f"Không tìm thấy khối duy nhất cho '{prefix}': {ks}")
        return blocks.pop(ks[0])

    out: list = []

    def h(level: int, text: str):
        p = R.doc.add_heading(text, level=level)
        body.remove(p._p)
        if level == 1:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.page_break_before = True
        out.append(p._p)

    def para(text: str, bullet=False, bold_label=False):
        p = R.doc.add_paragraph(style="List Bullet" if bullet else None)
        for i, part in enumerate(text.split("**")):
            if part:
                p.add_run(part).bold = bold_label or i % 2 == 1
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        body.remove(p._p)
        out.append(p._p)

    def put(els):
        out.extend(els)

    def split_at(els, starts_with: str):
        """Tách danh sách phần tử tại đoạn có văn bản bắt đầu bằng starts_with."""
        for i, e in enumerate(els):
            if _ptext(e).startswith(starts_with):
                return els[:i], els[i:]
        raise KeyError(starts_with)

    # ---------------------------------------------------------------- lấy khối cũ
    b11 = take("1.1 ")      # từ giữa kỳ đến cuối kỳ
    b12 = take("1.2 ")      # mục tiêu
    b13 = take("1.3 ")      # câu hỏi + tiêu chí
    b14 = take("1.4 ")      # đóng góp
    drop_15 = take("1.5 ")  # bố cục → đã viết lại trong Lời mở đầu
    b2 = take("Chương 2")   # đoạn dẫn của chương 2 cũ
    b21, b22, b23, b24 = take("2.1 "), take("2.2 "), take("2.3 "), take("2.4 ")
    b12_goal, b12_scope = split_at(b12, "Ngoài phạm vi")
    # hình "Giữa kỳ: recall theo loại tấn công" nằm cuối khối 2.4 → chuyển về mục 1.4
    idx = next(i for i, e in enumerate(b24) if e.find(".//" + qn("w:drawing")) is not None)
    b24_text, b24_fig = b24[:idx], b24[idx:]

    # ================================================================ CHƯƠNG 1
    h(1, "CHƯƠNG 1. GIỚI THIỆU")
    h(2, "1.1. Tổng quan về botnet IoT và phát hiện bất thường tại edge")
    for t in INTRO_11:
        para(t)
    h(2, "1.2. Tổng quan về Moving Target Defence")
    for t in INTRO_12:
        para(t)
    h(2, "1.3. Giới thiệu các bài báo nền")
    bullets = [e for e in b21 if _style(e) == "ListBullet"]
    titles = ["1.3.1. Bài báo chính – Masud et al. (2025)", "1.3.2. Bài báo tham chiếu kỹ thuật – Meidan et al. (2018)"]
    for t, e in zip(titles, bullets):
        h(3, t)
        bp = Paragraph(e, R.doc)
        bp.style = R.doc.styles["Normal"]
        # bỏ nhãn đậm "Paper chính – Masud et al. (2025):" (đã thành tiêu đề mục)
        lead = bp.runs[0] if bp.runs else None
        if lead is not None and lead.bold and lead.text.rstrip().endswith(":"):
            lead.text = "Bài báo " if "Masud" in lead.text else "Bài báo đề xuất "
            lead.bold = False
        put([e])
    put([e for e in b21 if e not in bullets])
    h(2, "1.4. Kết quả bài giữa kỳ và khoảng trống nghiên cứu")
    put(b11)
    put(b24_fig)

    # ================================================================ CHƯƠNG 2
    h(1, "CHƯƠNG 2. MỤC TIÊU NGHIÊN CỨU")
    h(2, "2.1. Mục tiêu tổng quát")
    para(GOAL_21)
    put(b12_goal)
    h(2, "2.2. Đối tượng và phạm vi nghiên cứu")
    for label, items in SCOPE_22:
        para(label, bold_label=True)
        for it in items:
            para(it, bullet=True)
    put(b12_scope)
    h(2, "2.3. Câu hỏi nghiên cứu và tiêu chí thành công (chốt trước)")
    put(b13)
    h(2, "2.4. Đóng góp mới so với giữa kỳ")
    put(b14)

    # ================================================================ CHƯƠNG 3
    h(1, "CHƯƠNG 3. DỮ LIỆU VÀ PHƯƠNG PHÁP")
    h(2, "3.1. Tổng quan quy trình thực hiện")
    para(FLOW_31)
    h(2, "3.2. Dữ liệu và chống rò rỉ")
    put(b22)
    h(2, "3.3. Các model và quy tắc quyết định dùng lại từ giữa kỳ")
    for e in b2:   # đoạn dẫn "Chương này chỉ tóm tắt…" → "Mục này…"
        for t in e.iter(qn("w:t")):
            if t.text:
                t.text = t.text.replace("Chương này chỉ tóm tắt", "Mục này chỉ tóm tắt")
    put(b2)
    put(b23)
    h(2, "3.4. CK1 – Bắt flood tcp/udp giả mạo nguồn")
    drop("Chương 3")
    for new, old in (("3.4.1. Phân tích nguyên nhân gốc", "3.1 "), ("3.4.2. Bộ đếm độ mới nguồn (NR) và V3", "3.2 "),
                     ("3.4.3. V4 – ensemble AE nhỏ theo nhóm đặc trưng (KitNET-lite)", "3.3 "),
                     ("3.4.4. Thiết lập thí nghiệm", "3.4 ")):
        h(3, new)
        put(take(old))
    h(2, "3.5. CK2 – MTD lai vòng kín trên mạng giả lập")
    drop("Chương 4")
    h(3, "3.5.1. Thiết kế mạng giả lập")
    put(take("4.1 "))
    h(3, "3.5.2. Kẻ tấn công, MTD và chi phí")
    put(take("4.2 "))
    h(2, "3.6. CK3 – Học liên kết thay cho huấn luyện tập trung")
    drop("Chương 5")
    put(take("5.1 "))
    h(2, "3.7. Hệ thống demo 4 tầng")
    drop("Chương 6")
    put(b24_text)
    for new, old in (("3.7.1. Gói triển khai V3 (AI → Backend)", "6.1 "), ("3.7.2. Backend", "6.2 "),
                     ("3.7.3. Dashboard", "6.3 ")):
        h(3, new)
        put(take(old))

    # ================================================================ CHƯƠNG 4
    h(1, "CHƯƠNG 4. KẾT QUẢ THỰC NGHIỆM")
    h(2, "4.1. Kết quả CK1 – bắt flood tcp/udp")
    for new, old in (("4.1.1. Kết quả tổng quan", "3.5 "), ("4.1.2. Kết quả theo thiết bị", "3.6 "),
                     ("4.1.3. Báo động giả của NR", "3.7 "), ("4.1.4. Kiểm định thống kê", "3.8 "),
                     ("4.1.5. Ablation cửa sổ n, độ trễ phát hiện và kiểm tra tái lập", "3.9 "),
                     ("4.1.6. Chi phí ở edge", "3.10 ")):
        h(3, new)
        put(take(old))
    h(2, "4.2. Kết quả CK2 – MTD lai vòng kín")
    put(take("4.3 "))
    h(2, "4.3. Kết quả CK3 – học liên kết")
    h(3, "4.3.1. Kết quả theo cách gộp và kịch bản")
    put(take("5.2 "))
    if any(k.startswith("5.4 ") for k in blocks):
        h(3, "4.3.2. Hậu kiểm: chạy FedAvg nhiều vòng hơn (post-hoc)")
        put(take("5.4 "))
    h(2, "4.4. Kiểm thử hệ thống demo")
    put(take("6.4 "))
    drop("Chương 7")
    h(2, "4.5. Đối chiếu tiêu chí đã chốt trước")
    put(take("7.1 "))
    h(2, "4.6. So sánh kết quả với các bài báo")
    put(take("7.2 "))

    # ================================================================ CHƯƠNG 5
    h(1, "CHƯƠNG 5. THẢO LUẬN")
    h(2, "5.1. Về MTD lai vòng kín (CK2)")
    put(take("4.4 "))
    h(2, "5.2. Về học liên kết (CK3)")
    put(take("5.3 "))
    h(2, "5.3. An toàn và đạo đức")
    put(take("7.4 "))

    # ================================================================ CHƯƠNG 6
    h(1, "CHƯƠNG 6. GIỚI HẠN CỦA NGHIÊN CỨU")
    put(take("7.3 "))

    # ================================================================ CHƯƠNG 7
    h(1, "CHƯƠNG 7. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")
    concl = take("7.5 ")
    done, future = split_at(concl, "Hướng phát triển:")
    h(2, "7.1. Kết luận")
    put(done)
    h(2, "7.2. Hướng phát triển")
    put(future[1:])          # bỏ nhãn "Hướng phát triển:" (đã thành tiêu đề)

    h(1, "TÀI LIỆU THAM KHẢO")
    put(take("7.6 "))
    h(1, "PHỤ LỤC")
    drop("Phụ lục")
    for new, old in (("A. Hướng dẫn tái lập (tại thư mục DT043-CK/src)", "A. "), ("B. Cấu trúc kết quả cuối kỳ", "B. "),
                     ("C. Mã nguồn mới so với giữa kỳ", "C. ")):
        h(2, new)
        put(take(old))

    left = {k: v for k, v in blocks.items() if v and k != "_pre"}
    if left or blocks.get("_pre"):
        raise RuntimeError(f"Còn khối chưa xếp: {list(left)} / _pre={len(blocks.get('_pre', []))}")
    for e in out:
        sentinel.addprevious(e)

    _renumber_captions(R, out)
    _fix_section_refs(out)


def _renumber_captions(R: Report, els) -> None:
    """Bảng N./Hình N. → Bảng c.k:/Hình c.k: theo chương; sửa '(Hình N)' trong văn bản; chú thích in đậm như mẫu."""
    chap = 0
    cnt = {"Bảng": 0, "Hình": 0}
    remap = {"Bảng": {}, "Hình": {}}
    caps = []
    for e in els:
        if e.tag != qn("w:p"):
            continue
        st = _style(e)
        txt = _ptext(e)
        if st == "Heading1":
            m = re.match(r"CHƯƠNG (\d+)", txt)
            chap = int(m.group(1)) if m else 0   # TÀI LIỆU THAM KHẢO / PHỤ LỤC → PL.n
            cnt = {"Bảng": 0, "Hình": 0}
            continue
        m = CAPTION_RE.match(txt)
        if m and st in (None, "Normal"):
            kind, old = m.group(1), m.group(2)
            cnt[kind] += 1
            new = f"{chap}.{cnt[kind]}" if chap else f"PL.{cnt[kind]}"
            remap[kind][old] = new
            caps.append((e, kind, old, new))
    for e, kind, old, new in caps:
        p = Paragraph(e, R.doc)
        rest = p.text[len(f"{kind} {old}. "):]
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        r1 = p.add_run(f"{kind} {new}: ")
        r1.bold = True
        r1.font.size = Pt(12)
        r2 = p.add_run(rest)
        r2.bold = True
        r2.font.size = Pt(12)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ref_re = re.compile(r"(Bảng|Hình) (\d+)(?=[)\s,.;:])")
    cap_ids = {id(c[0]) for c in caps}
    for e in els:
        if e.tag != qn("w:p") or id(e) in cap_ids:
            continue
        for t in e.iter(qn("w:t")):
            if t.text and ref_re.search(t.text):
                t.text = ref_re.sub(lambda m: f"{m.group(1)} {remap[m.group(1)].get(m.group(2), m.group(2))}", t.text)


def _fix_section_refs(els) -> None:
    pat = re.compile(r"([Mm]ục) (3\.7|3\.9|5\.4)(?!\.\d)|\(Chương 6\)")
    for e in els:
        if e.tag != qn("w:p") or _style(e) in ("Heading1", "Heading2", "Heading3"):
            continue
        for t in e.iter(qn("w:t")):
            if t.text and pat.search(t.text):
                t.text = pat.sub(lambda m: (f"{m.group(1)} {SECTION_MAP[m.group(2)]}" if m.group(1)
                                            else "(các mục 3.7.1–3.7.3)"), t.text)
