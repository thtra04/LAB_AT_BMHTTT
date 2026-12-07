"""Lời thoại, số liệu cần nhớ, hỏi–đáp và kết luận của bài cuối kỳ – sinh từ số liệu thật (deck_ck.json đang dựng).

Dùng chung cho: ghi chú người nói trong slide (build_deck_ck.js), kịch bản .md/.docx và phụ đề video (build_ck_video.py).
"""
from __future__ import annotations


def vn(x, d=3):
    """Số kiểu Việt Nam: dấu phẩy thập phân."""
    return "–" if x is None else f"{x:.{d}f}".replace(".", ",")


def sg(x, d=3):
    """Số có dấu kiểu Việt Nam (+0,034 / −0,144), không có "−0"."""
    if x is None:
        return "–"
    if abs(x) < 0.5 * 10 ** -d:
        return "0"
    return ("+" if x > 0 else "−") + f"{abs(x):.{d}f}".replace(".", ",")


def mag(x):
    """Độ lớn đọc thành lời: 3,1e7 → "khoảng 31 triệu"."""
    if x is None or x != x:
        return "–"
    for v, w in ((1e9, "tỉ"), (1e6, "triệu"), (1e3, "nghìn")):
        if x >= v:
            return f"khoảng {x / v:.0f} {w}"
    return f"khoảng {x:.0f}"


def pc(x, d=1):
    return "–" if x is None else f"{100 * x:.{d}f}".replace(".", ",") + "%"


def build(D: dict, demo: dict) -> dict:
    K, G = D["ck1"]["configs"], D["gk"]
    v1, v3, iff, v4 = K["V1int8"], K["V1int8+NR"], K["IF"], K["V4int8"]
    F, B, T = D["ck1"]["fresh"], D["ck1"]["bench"], D["ck1"]["tests"]
    devs = D["ck1"]["devices"]
    over = [d for d in devs if d["fpr_v3"] > 0.005]
    worst = max(devs, key=lambda d: d["fpr_v3"])
    add = B["v1+nr"]["p95_us"] - B["v1"]["p95_us"]
    p2 = T["CK-RQ2: V3 > V1 int8"]
    v4_fix = (v4["rec_tcp"] or 0) >= 0.9

    def pol(att, name):
        return next((r for r in D["ck2"]["policies"] if r["attacker"] == att and r["policy"] == name), {})

    def same(att, name):
        return next((r for r in D["ck2"]["same"] if r["attacker"] == att and r["policy"] == name), {})

    e1, e3, es = pol("evasive", "hybrid V1 T=60"), pol("evasive", "hybrid V3 T=60"), same("evasive", "hybrid V3 T=60")
    m1, m3, ms = pol("mixed", "hybrid V1 T=60"), pol("mixed", "hybrid V3 T=60"), same("mixed", "hybrid V3 T=60")
    en = pol("evasive", "none")
    cen = D["ck3"]["central"]

    def dl(g, a):
        return next((r["delta_mean"] for r in D["ck3"]["delta"] if r["aggregator"] == g and r["attack"] == a), None)

    s3 = {(r["aggregator"], r["attack"]): r for r in D["ck3"]["summary"]}
    boost_ratio = ((s3.get(("fedavg", "boost"), {}).get("best_val_median") or float("nan"))
                   / (s3.get(("fedavg", "none"), {}).get("best_val_median") or float("nan")))
    bd = next((r for r in D["ck3"]["delta"] if r["aggregator"] == "fedavg" and r["attack"] == "boost"), {})
    bmin, bmax = bd.get("delta_min"), bd.get("delta_max")

    crit = D["crit"]
    ok = [c["RQ"] for c in crit if c["pass"]]
    bad = [c["RQ"] for c in crit if not c["pass"]]
    tr = D["trace"]

    narr = {
        "title": ["Em chào thầy và các bạn. Em là Hoàng Thanh Trà. Đây là bài cuối kỳ của đề tài DT043, nâng cấp từ bài "
                  "giữa kỳ: phát hiện botnet IoT ngay tại edge và Moving Target Defence lai vòng kín."],
        "gaps": ["Bài giữa kỳ để lại ba lỗ hổng: autoencoder bỏ sót flood tcp/udp của BASHLITE, MTD chưa có vòng kín từ bộ "
                 "phát hiện, và model phải huấn luyện tập trung.",
                 "Em nâng cấp theo ba hướng CK1, CK2, CK3, với sáu tiêu chí chốt trước khi chạy và không chỉnh theo kết quả."],
        "cause": [f"Nguyên nhân gốc là IP nguồn bị giả mạo: {pc(F['tcp'])} gói flood tcp có IP nguồn chưa từng thấy, trong "
                  f"benign chỉ {pc(F['benign_min'], 2)} đến {pc(F['benign_max'])}.",
                  "Một gói như vậy giống gói đầu của một luồng bình thường nên autoencoder bỏ qua; nhưng một chuỗi dài thì "
                  "benign không bao giờ có, nên cần tín hiệu theo tốc độ."],
        "method": ["Em thêm bộ đếm độ mới nguồn NR: đếm số gói nguồn mới trong 100 gói gần nhất, cảnh báo khi vượt k sao, "
                   "chọn chỉ trên benign sao cho không báo động giả.",
                   "V3 cảnh báo khi V1 int8 hoặc NR cảnh báo; trên edge chỉ cần bộ đệm 100 byte. Em thử thêm V4 – ensemble "
                   "autoencoder kiểu Kitsune – để xem đổi kiến trúc có tự sửa được không."],
        "ck1res": [f"Trên 45 lần chạy, V3 nâng macro-F1 từ {vn(v1['macro_f1'])} lên {vn(v3['macro_f1'])}, recall tcp và udp "
                   f"lên {vn(v3['rec_tcp'], 2)}, vượt cả Isolation Forest {vn(iff['macro_f1'])}; Wilcoxon p bằng "
                   f"{vn(p2['p'], 4)}.",
                   f"V4 đổi kiến trúc cũng bắt được tcp/udp với recall {vn(v4['rec_tcp'], 2)}." if v4_fix else
                   f"Còn V4 đổi kiến trúc thì không sửa được tcp/udp: recall chỉ {vn(v4['rec_tcp'], 2)}, tức là thiếu tín "
                   "hiệu chứ không phải thiếu model."],
        "ck1cost": [f"Cái giá là báo động giả: FPR trung bình tăng từ {vn(v1['fpr'], 4)} lên {vn(v3['fpr'], 4)}, vượt mục "
                    f"tiêu 0,005 ở {len(over)} thiết bị, nhiều nhất {worst['dev']}, do benign đoạn sau có đợt nhiều nguồn "
                    "mới hơn đoạn dùng để chọn k sao.",
                    f"Chi phí edge gần như bằng 0: thêm {vn(add, 2)} micro-giây và "
                    f"{int(B['v1+nr']['nr_state_bytes'])} byte mỗi thiết bị."],
        "ck2design": ["CK2 dựng mạng giả lập đúng topology của bài báo chính: tám máy ảo, mục tiêu V8; bảy máy ảo phát lại "
                      "lưu lượng thật, bộ phát hiện thật kích hoạt shuffle và diversity.",
                      "Kẻ tấn công né tránh chỉ dùng flood tcp/udp – đúng điểm mù của bản giữa kỳ. Bây giờ em demo. "
                      "(Alt + Tab sang trình duyệt)"],
        "ck2res": [f"Với kẻ tấn công né tránh, MTD lai dùng V1 để mất V8 ở {pc(e1.get('asr'), 0)} số lần chạy, lai dùng V3 "
                   f"chỉ {pc(e3.get('asr'), 0)}; time-based cùng số lần MTD mất {pc(es.get('asr_time_same_moves'), 0)}.",
                   (f"Với kẻ tấn công hỗn hợp, V1 và V3 gần như ngang nhau: {pc(m1.get('asr'), 0)} và "
                    f"{pc(m3.get('asr'), 0)}, vì autoencoder vốn bắt tốt tám loại còn lại."
                    if abs((m1.get('asr') or 0) - (m3.get('asr') or 0)) < 0.05 else
                    f"Với kẻ tấn công hỗn hợp, khoảng cách nhỏ hơn: {pc(m1.get('asr'), 0)} so với {pc(m3.get('asr'), 0)} – "
                    "V1 chỉ để lọt những lúc bot đang flood tcp/udp đúng khi đi qua máy ảo mà nó không thấy.")],
        "ck2trace": [f"Cùng một seed: với V1, {tr['V1']}; với V3, {tr['V3']}."],
        "ck3": [f"CK3: chín gateway học liên kết, scaler và ngưỡng giữ tại chỗ. FedAvg đạt macro-F1 "
                f"{vn(cen['fedavg_none_macro_f1_9'])}, so với {vn(cen['centralized_macro_f1_9'])} khi huấn luyện tập trung – "
                "chênh chủ yếu ở vài thiết bị có hành vi khác số đông.",
                f"Đầu độc dữ liệu của một client gần như không ảnh hưởng: FedAvg {sg(dl('fedavg', 'data'))}, median "
                f"{sg(dl('median', 'data'))}. Khuếch đại cập nhật thì phá hủy model FedAvg – val loss tăng "
                f"{mag(boost_ratio)} lần – nhưng macro-F1 lại dao động từ {sg(bmin)} đến {sg(bmax)} tùy seed, vì ngưỡng cục "
                "bộ biến model hỏng thành thước đo khoảng cách. Median và trimmed-mean giữ model lành. Bài học: máy chủ phải "
                "giám sát val loss, không chỉ nhìn macro-F1."],
        "criteria": [f"Đối chiếu tiêu chí chốt trước: đạt {len(ok)} trên {len(crit)} mục"
                     + (f" – {', '.join(ok)}" if ok else "") + (f"; không đạt {', '.join(bad)}" if bad else "")
                     + ". Em giữ nguyên tiêu chí, nguyên nhân phân tích trong báo cáo."],
        "conclusion": [D["concl"]["say"],
                       "Hạn chế: chưa có Raspberry Pi thật, NR dựa vào việc kẻ tấn công giả mạo nguồn, và mạng giả lập dùng "
                       "hằng số giả định. Mã nguồn và hướng dẫn chạy lại có trên GitHub. Em cảm ơn thầy và các bạn đã lắng nghe."],
    }
    demo_txt = {
        "health": "Backend đã nạp 9 gói V3: mỗi thiết bị một model V1 int8 kèm bộ đếm NR, có kiểm tra SHA-256.",
        "tcp": f"Phát lại flood tcp của Ennio – đúng loại giữa kỳ bỏ sót hoàn toàn: nay {demo['tcp']['n_alarm_windows']} trên "
               f"{demo['tcp']['n_windows']} cửa sổ cảnh báo, lý do {demo['tcp']['alarm_reason']}.",
        "tcp_expect": f"{demo['tcp']['n_alarm_windows']}/{demo['tcp']['n_windows']} cửa sổ cảnh báo; AE "
                      f"{demo['tcp']['n_alarm_ae']}, NR {demo['tcp']['n_alarm_nr']}; lý do {demo['tcp']['alarm_reason']}",
        "benign": f"Còn benign của Ennio: {demo['benign']['n_alarm_windows']} cửa sổ cảnh báo.",
        "benign_expect": f"{demo['benign']['n_alarm_windows']}/{demo['benign']['n_windows']} cửa sổ cảnh báo",
        "emu_v1": f"Mạng giả lập, kẻ tấn công né tránh, MTD lai dùng V1: {demo['emu_V1']}.",
        "emu_v1_expect": demo["emu_V1"],
        "emu_v3": f"Đổi sang V3: {demo['emu_V3']}. Em quay lại slide.",
        "emu_v3_expect": demo["emu_V3"],
    }
    numbers = [
        ("Ma trận CK1", "9 thiết bị × 5 seed = 45 lần chạy, 13 cấu hình trên cùng lưới đánh giá"),
        ("Nguyên nhân gốc", f"{pc(F['tcp'])} gói tcp flood có IP nguồn mới; benign {pc(F['benign_min'], 2)}–{pc(F['benign_max'])}"),
        ("V1 int8 → V3", f"macro-F1 {vn(v1['macro_f1'])} → {vn(v3['macro_f1'])} · TPR {vn(v1['tpr'])} → {vn(v3['tpr'])} · "
                         f"FPR {vn(v1['fpr'], 4)} → {vn(v3['fpr'], 4)}"),
        ("Recall tcp / udp của V3", f"{vn(v3['rec_tcp'])} / {vn(v3['rec_udp'])} (V1 int8: {vn(v1['rec_tcp'], 2)} / {vn(v1['rec_udp'], 2)})"),
        ("Isolation Forest / V4 int8", f"macro-F1 {vn(iff['macro_f1'])} / {vn(v4['macro_f1'])}"),
        ("Wilcoxon V3 > V1 int8", f"p = {vn(p2['p'], 4)}, thắng {p2['wins']}/9 thiết bị"),
        ("Chi phí NR ở edge", f"+{vn(add, 2)} µs p95, {int(B['v1+nr']['nr_state_bytes'])} B trạng thái"),
        ("CK2 né tránh, lai T=60", f"ASR V1 {vn(e1.get('asr'))} · V3 {vn(e3.get('asr'))} · không MTD {vn(en.get('asr'))}"),
        ("CK3", f"FedAvg {vn(cen['fedavg_none_macro_f1_9'])} vs tập trung {vn(cen['centralized_macro_f1_9'])}"),
        ("Tiêu chí", f"đạt {len(ok)}/{len(crit)}"),
    ]
    qa = [
        ("NR có dễ bị né không?",
         "Có, nếu kẻ tấn công không giả mạo nguồn hoặc flood chậm dưới k sao trên 100 gói. Khi đó flood quay lại vùng mà "
         "autoencoder thấy được, và không giả mạo thì dễ truy vết, chặn theo IP. NR không thay autoencoder mà bổ sung."),
        ("Sao không hạ ngưỡng autoencoder cho bắt tcp/udp?",
         "Giữa kỳ đã thử hậu kiểm: ngưỡng p75 bắt được nhưng cần cửa sổ ~1400 mẫu và FPR ~0,02. NR bắt sau vài chục gói với "
         "chi phí gần bằng 0."),
        ("Vì sao FPR của V3 vượt 0,005?",
         "k sao chọn để FPR = 0 trên DSopt, nhưng đoạn benign test có đợt nhiều nguồn mới dày hơn – trôi phân phối theo thời "
         "gian. Em không chỉnh k sao hay tiêu chí sau khi thấy kết quả; hướng tiếp là hiệu chỉnh k sao trên nhiều đoạn benign."),
        ("Mạng giả lập có phải mạng thật không?",
         "Không. Đó là mô phỏng sự kiện rời rạc trong bộ nhớ: topology và ASP lấy từ bài báo, lưu lượng là N-BaIoT phát lại, "
         "bộ phát hiện là model thật. Không có gói tin thật nào được gửi."),
        ("Sao shuffle một mình gần như vô dụng, trái với bài báo?",
         "Bài báo đánh giá tĩnh bằng chỉ số rủi ro. Trong vòng kín, shuffle chỉ làm bot mất chỗ đứng với xác suất 0,5 và có "
         "thể dời máy bị chiếm tới gần mục tiêu; diversity tái tạo hệ thống nên xóa hẳn. Ngoài ra lần chạy đầu em phát hiện "
         "phép shuffle tổng quát hóa từ ví dụ của bài báo làm đứt vĩnh viễn đường tới mục tiêu – kết quả đẹp giả tạo – nên em "
         "đổi sang shuffle hoán đổi vị trí, giữ nguyên độ khó của đồ thị, và ghi rõ trong nhật ký."),
        ("So với bài báo chính thì đóng góp là gì?",
         "Bài báo chỉ có MTD theo thời gian và không có bộ phát hiện. Em giữ topology, CVE, ASP của bài và thêm vòng kín: "
         "detector thật → MTD sự kiện, rồi so sánh ở cùng số lần MTD."),
        ("Học liên kết có bảo đảm riêng tư không?",
         "Chỉ giảm việc gửi dữ liệu thô; trọng số vẫn có thể rò thông tin. Em chưa dùng differential privacy hay mã hóa – nằm "
         "trong hướng phát triển."),
        ("Sao không chạy trên Raspberry Pi?",
         "Em không có phần cứng nên dùng profile edge giả lập 1 lõi E-core như giữa kỳ; biên an toàn lớn nhưng chưa đo trực "
         "tiếp, em ghi rõ trong hạn chế."),
    ]
    return {"narr": narr, "demo": demo_txt, "numbers": numbers, "qa": qa}
