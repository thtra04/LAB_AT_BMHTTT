// Slide thuyết trình CUỐI KỲ DT043-CK (~5 phút, 13 slide chính + phụ lục).
// Chạy (tại DT043-CK/src):  python report/export_deck_ck.py  rồi  node report/build_deck_ck.js
// Số liệu và lời thoại (ghi chú người nói) lấy từ report/deck_ck.json – cùng nguồn với kịch bản và video mẫu.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");
const { applyTheme } = require("./apply_theme.js");

const HERE = __dirname;
const ROOT = path.resolve(HERE, "..");
const FIG = path.join(ROOT, "results", "figures");
const D = JSON.parse(fs.readFileSync(path.join(HERE, "deck_ck.json"), "utf8"));
const OUT = path.join(ROOT, "..", "tailieu", "thuyet_trinh", "SlideThuyetTrinh_CK_DT043_1150080120_HoangThanhTra.pptx");
const THEME = {
  name: "DT043 CK Edge Defense", headFontFace: "Times New Roman", bodyFontFace: "Times New Roman",
  colors: { dk1: "1B2430", lt1: "FFFFFF", dk2: "0B1F33", lt2: "EAF2F5", accent1: "0E9F8E", accent2: "F2A541",
    accent3: "D64545", accent4: "5B6B7C", accent5: "2E6FB0", accent6: "3A9D5D", hlink: "2E6FB0", folHlink: "5B6B7C" },
};
const HEX = THEME.colors;
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "DT043-CK – Phát hiện botnet IoT tại edge và MTD lai vòng kín";
pres.author = "Hoàng Thanh Trà";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "DARK", background: { color: HEX.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.55, w: 11.7, h: 1.4, fontSize: 38, bold: true,
      color: C.background1, fontFace: THEME.headFontFace, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.2, w: 11.7, h: 2.6, fontSize: 24,
      color: C.background2, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: HEX.lt1 }, margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.85, fontSize: 30, bold: true,
      color: C.text2, fontFace: THEME.headFontFace, valign: "middle", margin: 0 }, text: "" } },
    { text: { text: "DT043-CK · Hoàng Thanh Trà · 1150080120", options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: HEX.accent4, align: "right" },
});

// ------------------------------------------------------------------ helpers
async function icon(Comp, color, px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: px }));
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}
async function iconCircle(s, Comp, x, y, d, fill, name) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: name + "-c" });
  const p = d * 0.25;
  s.addImage({ data: await icon(Comp, HEX.lt1), x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, objectName: name + "-i" });
}
function text(s, t, o) { s.addText(t, { isTextBox: true, margin: 0, fontSize: 15, color: C.text1, valign: "top", ...o }); }
function card(s, x, y, w, h, fill, name) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: fill },
    shadow: { type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 }, objectName: name });
}
function stat(s, x, y, w, big, label, color, name) {
  text(s, big, { x, y, w, h: 0.8, fontSize: 34, bold: true, color, objectName: name + "-n" });
  text(s, label, { x, y: y + 0.8, w, h: 0.7, fontSize: 13, color: C.accent4, objectName: name + "-l" });
}
function kicker(s, k) { text(s, k, { x: 0.6, y: 0.12, w: 12.1, h: 0.3, fontSize: 13, bold: true, color: C.accent5, charSpacing: 1 }); }
function bullets(s, items, o) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { isTextBox: true, margin: 0, fontSize: 16, color: C.text1, paraSpaceAfter: 6, valign: "top", ...o });
}
function img(s, file, x, y, w, h, name) {
  const p = path.join(FIG, file);
  if (!fs.existsSync(p)) { text(s, "[thiếu hình " + file + "]", { x, y, w, h, color: C.accent3 }); return; }
  s.addImage({ path: p, x, y, w, h, objectName: name, sizing: { type: "contain", w, h } });
}
function table(s, rows, o) {
  s.addTable(rows.map((r, i) => r.map((c) => ({ text: String(c), options: { bold: i === 0, color: i === 0 ? HEX.lt1 : HEX.dk1,
    fill: { color: i === 0 ? HEX.accent1 : (i % 2 ? "FFFFFF" : HEX.lt2) } } }))),
  { border: { type: "solid", pt: 0.5, color: "D0DAE0" }, valign: "middle", margin: 0.04, ...o });
}
const f = (v, d = 3) => (v === null || v === undefined ? "–" : Number(v).toFixed(d));
const sgn = (v, d = 3) => (v === null || v === undefined ? "–" : Math.abs(v) < 0.5 * 10 ** -d ? "0" : (v > 0 ? "+" : "−") + Math.abs(Number(v)).toFixed(d));
const pct = (v, d = 0) => (v === null || v === undefined ? "–" : (Number(v) * 100).toFixed(d) + "%");
const content = (sec) => pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
const notes = (s, key) => s.addNotes((D.narr[key] || []).join(" "));
const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt",
  titleFontFace: "+mn-lt", legendFontFace: "+mn-lt", catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.accent4,
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, dataLabelFontSize: 11, dataLabelColor: HEX.dk1,
  valGridLine: { color: "D9E1E7", size: 0.5 }, catGridLine: { style: "none" } };

async function main() {
  const K = D.ck1.configs, G = D.gk;
  const v1 = K.V1int8, v3 = K["V1int8+NR"], ifr = K.IF, v4 = K.V4int8;
  let s, sec;
  const section = (t) => { pres.addSection({ title: t }); return t; };

  // 1 ---------------------------------------------------------------- bìa
  sec = section("Mở đầu");
  s = pres.addSlide({ masterName: "DARK", sectionTitle: sec });
  s.addText("Phát hiện botnet IoT tại edge và MTD lai vòng kín", { placeholder: "title" });
  s.addText([
    { text: "Đề tài DT043 · Bài cuối kỳ An toàn Bảo mật Hệ thống thông tin", options: { breakLine: true } },
    { text: "Tên: Hoàng Thanh Trà", options: { breakLine: true } },
    { text: "MSSV: 1150080120", options: { breakLine: true } },
    { text: "Lớp: 11_ĐHCNPM_2" },
  ], { placeholder: "body" });
  await iconCircle(s, fa.FaShieldHalved, 0.8, 0.55, 0.9, HEX.accent1, "logo");
  text(s, "1. Từ giữa kỳ đến cuối kỳ   ·   2. CK1 bắt flood   ·   3. CK2 MTD vòng kín   ·   4. CK3 học liên kết   ·   5. Kết luận",
    { x: 0.8, y: 6.35, w: 11.7, h: 0.45, fontSize: 15, color: HEX.accent2 });
  notes(s, "title");

  // 2 ---------------------------------------------------------------- 3 lỗ hổng giữa kỳ
  sec = section("1. Từ giữa kỳ đến cuối kỳ");
  s = content(sec);
  kicker(s, "PHẦN 1 · TỪ GIỮA KỲ ĐẾN CUỐI KỲ");
  s.addText("Giữa kỳ để lại 3 lỗ hổng → 3 hướng nâng cấp", { placeholder: "title" });
  const gaps = [
    [fa.FaBug, HEX.accent3, "Bỏ sót flood tcp/udp", `AE: recall tcp/udp 0,42–0,47, TPR ${f(G.b0.tpr)}`, "CK1 · bộ đếm độ mới nguồn (NR) → V3"],
    [fa.FaArrowsRotate, HEX.accent5, "MTD chưa có vòng kín", "Mô phỏng xác suất, không có lưu lượng, không có kẻ tấn công di chuyển",
      "CK2 · mạng giả lập topology bài báo + detector thật"],
    [fa.FaServer, HEX.accent2, "Huấn luyện tập trung", "Phải gom lưu lượng mọi thiết bị về một nơi", "CK3 · học liên kết, chống đầu độc"],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.45, 3.8, 3.3, HEX.lt2, "gap" + i);
    await iconCircle(s, gaps[i][0], x + 0.25, 1.65, 0.75, gaps[i][1], "gi" + i);
    text(s, gaps[i][2], { x: x + 1.15, y: 1.7, w: 2.5, h: 0.7, fontSize: 18, bold: true, color: C.text2, valign: "middle" });
    text(s, gaps[i][3], { x: x + 0.25, y: 2.6, w: 3.3, h: 1.0, fontSize: 14 });
    text(s, "→ " + gaps[i][4], { x: x + 0.25, y: 3.65, w: 3.3, h: 0.9, fontSize: 14, bold: true, color: gaps[i][1] });
  }
  text(s, "6 tiêu chí CK-RQ1…6 chốt ngày 07/12/2026 TRƯỚC khi chạy (SHA-256 trong nhật ký) – không chỉnh theo kết quả",
    { x: 0.6, y: 5.0, w: 12.1, h: 0.4, fontSize: 15, italic: true, color: C.accent4 });
  bullets(s, ["CK-RQ1–3: V3 bắt tcp/udp ở ≥ 8/9 thiết bị, FPR ≤ 0,005; hơn V1 và IF; chi phí edge ≤ 1 µs, ≤ 1 KB",
    "CK-RQ4: V4 KitNET-lite (thăm dò) · CK-RQ5: MTD lai V3 giảm ≥ 20% tỉ lệ chiếm mục tiêu · CK-RQ6: FL ≈ tập trung, chống đầu độc"],
  { x: 0.6, y: 5.5, w: 12.1, h: 1.3, fontSize: 14 });
  notes(s, "gaps");

  // 3 ---------------------------------------------------------------- CK1 nguyên nhân gốc
  sec = section("2. CK1 bắt flood tcp/udp");
  s = content(sec);
  kicker(s, "PHẦN 2 · CK1 · NGUYÊN NHÂN GỐC");
  s.addText("Vì sao AE bỏ sót flood tcp/udp? Nguồn giả mạo", { placeholder: "title" });
  img(s, "fig_ck1_fresh_rate.png", 0.5, 1.4, 7.4, 3.0, "fresh-fig");
  const F = D.ck1.fresh;
  stat(s, 8.3, 1.5, 4.3, pct(F.tcp, 1), "gói tcp flood có IP nguồn chưa từng thấy (H_L0.01_weight ≈ 1)", HEX.accent3, "s1");
  stat(s, 8.3, 3.1, 4.3, `${pct(F.benign_min, 2)}–${pct(F.benign_max, 1)}`, "tỉ lệ đó trong benign test", HEX.accent1, "s2");
  bullets(s, ["Một gói \"nguồn mới\" là hợp lệ – giống gói đầu của một luồng benign → MSE thấp → AE bỏ qua.",
    "Nhưng một CHUỖI dài gói nguồn mới không bao giờ có trong benign → cần tín hiệu theo TỐC ĐỘ, không theo từng gói.",
    `Các loại tấn công khác: < ${pct(F.others_max, 2)} gói nguồn mới – AE vốn đã bắt tốt.`], { x: 0.6, y: 4.7, w: 12.1, h: 2.1 });
  notes(s, "cause");

  // 4 ---------------------------------------------------------------- CK1 phương pháp
  s = content(sec);
  kicker(s, "PHẦN 2 · CK1 · PHƯƠNG PHÁP");
  s.addText("V3 = V1 int8 HOẶC bộ đếm độ mới nguồn (NR)", { placeholder: "title" });
  const box = (x, y, w, h, t, fill, col, name) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.1, fill: { color: fill }, line: { color: fill }, objectName: name });
    text(s, t, { x, y, w, h, fontSize: 14, bold: true, color: col, align: "center", valign: "middle" });
  };
  const arrow = (x, y, name) => s.addShape(pres.shapes.RIGHT_ARROW, { x, y, w: 0.35, h: 0.32, fill: { color: HEX.accent4 }, line: { color: HEX.accent4 }, objectName: name });
  box(0.6, 2.35, 1.7, 1.5, "Gói t\n115 đặc trưng", HEX.lt2, C.text2, "pkt");
  arrow(2.4, 2.0, "a1"); arrow(2.4, 3.85, "a2");
  box(2.9, 1.6, 2.3, 1.0, "V1 int8\nMSE > tr*", HEX.dk2, C.background1, "ae1");
  arrow(5.3, 1.95, "a3");
  box(5.8, 1.6, 2.3, 1.0, "đa số trong\nws* mẫu", HEX.dk2, C.background1, "ae2");
  box(2.9, 3.6, 2.3, 1.0, "f_t = 1[H_L0.01_weight\n< 1,5]", HEX.accent1, C.background1, "nr1");
  arrow(5.3, 3.95, "a4");
  box(5.8, 3.6, 2.3, 1.0, "Σ f trong n = 100\n≥ k*", HEX.accent1, C.background1, "nr2");
  arrow(8.2, 2.95, "a5");
  box(8.7, 2.5, 1.3, 1.2, "HOẶC", HEX.accent2, C.text1, "or");
  arrow(10.1, 2.95, "a6");
  box(10.6, 2.5, 2.1, 1.2, "Cảnh báo\n→ MTD", HEX.accent3, C.background1, "alarm");
  bullets(s, ["k* = số cờ lớn nhất trong một cửa sổ trên benign DSopt + 1 (FPR = 0 trên DSopt, như cách chọn ws*); không dùng dữ liệu tấn công.",
    "Edge: 1 bộ đệm vòng 100 byte + 1 bộ đếm; mỗi gói 1 so sánh, 1 cộng, 1 trừ.",
    `Đối chứng V4 (KitNET-lite): ensemble AE theo nhóm ≤ 10 đặc trưng tương quan, int8, ${Math.round(D.ck1.configs.V4.params)} tham số – đổi kiến trúc có tự sửa được không?`],
  { x: 0.6, y: 4.95, w: 12.1, h: 1.9, fontSize: 15 });
  notes(s, "method");

  // 5 ---------------------------------------------------------------- CK1 kết quả
  s = content(sec);
  kicker(s, "PHẦN 2 · CK1 · KẾT QUẢ (9 THIẾT BỊ × 5 SEED, CÙNG LƯỚI ĐÁNH GIÁ)");
  s.addText(`V3: macro-F1 ${f(v1.macro_f1)} → ${f(v3.macro_f1)}, recall tcp/udp → ${f(v3.rec_tcp, 2)}`, { placeholder: "title" });
  const lab = ["V1 int8", "V4 int8", "IForest", "V3"];
  s.addChart(pres.charts.BAR, [{ name: "macro-F1", labels: lab, values: [v1.macro_f1, v4.macro_f1, ifr.macro_f1, v3.macro_f1] }],
    { x: 0.5, y: 1.35, w: 4.3, h: 3.9, barDir: "col", chartColors: [HEX.accent4, HEX.accent5, HEX.accent2, HEX.accent1],
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", valAxisMinVal: 0, valAxisMaxVal: 1.1,
      showLegend: false, showTitle: true, title: "macro-F1", titleFontSize: 14, titleColor: HEX.dk2, ...chartText, objectName: "f1" });
  s.addChart(pres.charts.BAR, [
    { name: "gafgyt/tcp", labels: lab, values: [v1.rec_tcp, v4.rec_tcp, ifr.rec_tcp, v3.rec_tcp] },
    { name: "gafgyt/udp", labels: lab, values: [v1.rec_udp, v4.rec_udp, ifr.rec_udp, v3.rec_udp] }],
  { x: 4.9, y: 1.35, w: 4.3, h: 3.9, barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent3, HEX.accent2],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", valAxisMinVal: 0, valAxisMaxVal: 1.15,
    showLegend: true, legendPos: "b", legendFontSize: 11, showTitle: true, title: "Recall tcp / udp", titleFontSize: 14, titleColor: HEX.dk2, ...chartText, objectName: "rec" });
  const T = D.ck1.tests;
  stat(s, 9.5, 1.45, 3.2, f(v3.tpr), `TPR của V3 (V1 int8: ${f(v1.tpr)})`, HEX.accent1, "tpr");
  stat(s, 9.5, 3.05, 3.2, f(v3.fpr, 4), `FPR của V3 (V1 int8: ${f(v1.fpr, 4)})`, HEX.accent3, "fpr");
  text(s, `Wilcoxon 9 thiết bị: V3 > V1 int8 p = ${f(T["CK-RQ2: V3 > V1 int8"].p, 4)} (thắng ${T["CK-RQ2: V3 > V1 int8"].wins}/9); `
    + `V4 > V1 p = ${f(T["CK-RQ4: V4 > V1"].p, 3)}. Thêm NR vào B0 hay IF cũng tăng tương tự → lợi ích đến từ tín hiệu tốc độ, không phụ thuộc model.`,
  { x: 0.6, y: 5.45, w: 12.1, h: 1.3, fontSize: 15 });
  notes(s, "ck1res");

  // 6 ---------------------------------------------------------------- CK1 đánh đổi + edge
  s = content(sec);
  kicker(s, "PHẦN 2 · CK1 · CÁI GIÁ: BÁO ĐỘNG GIẢ VÀ CHI PHÍ EDGE");
  s.addText("Cái giá của NR: FPR tăng ở vài thiết bị; chi phí edge ≈ 0", { placeholder: "title" });
  const dv = D.ck1.devices;
  s.addChart(pres.charts.BAR, [
    { name: "V1 int8", labels: dv.map((d) => d.dev), values: dv.map((d) => d.fpr_v1) },
    { name: "V3", labels: dv.map((d) => d.dev), values: dv.map((d) => d.fpr_v3) }],
  { x: 0.5, y: 1.35, w: 7.2, h: 4.0, barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent4, HEX.accent3],
    showValue: false, valAxisMinVal: 0, showLegend: true, legendPos: "b", legendFontSize: 11, showTitle: true,
    title: "FPR mức cửa sổ trên benign test (TB 5 seed) · mục tiêu ≤ 0,005", titleFontSize: 13, titleColor: HEX.dk2,
    ...chartText, catAxisLabelFontSize: 10, valAxisLabelFormatCode: "0.000", objectName: "fprdev" });
  const B = D.ck1.bench;
  stat(s, 8.1, 1.45, 2.3, "+" + f(B["v1+nr"].p95_us - B.v1.p95_us, 2) + " µs", "p95 thêm mỗi gói (≤ 1 µs)", HEX.accent1, "b1");
  stat(s, 10.5, 1.45, 2.3, Math.round(B["v1+nr"].nr_state_bytes) + " B", "trạng thái NR (≤ 1 KB)", HEX.accent1, "b2");
  stat(s, 8.1, 3.05, 2.3, f(D.ck1.delay["V1int8+NR"]["gafgyt/tcp"], 0), `gói tới cảnh báo tcp (V1: ${f(D.ck1.delay.V1int8["gafgyt/tcp"], 0)})`, HEX.accent5, "b3");
  stat(s, 10.5, 3.05, 2.3, f(B.v1_full.p95_us, 0) + " µs", "p95 đường đi đầy đủ V3", HEX.accent5, "b4");
  text(s, "Nguyên nhân FPR: k* chọn để FPR = 0 trên DSopt, nhưng benign test (đoạn sau) có đợt nhiều nguồn mới dày hơn – cùng hiện tượng "
    + "trôi phân phối đã làm ws* giữa kỳ dài. Không chỉnh n, k* hay tiêu chí sau khi thấy kết quả.", { x: 0.6, y: 5.55, w: 12.1, h: 1.2, fontSize: 14 });
  notes(s, "ck1cost");

  // 7 ---------------------------------------------------------------- CK2 thiết kế
  sec = section("3. CK2 MTD vòng kín");
  s = content(sec);
  kicker(s, "PHẦN 3 · CK2 · MẠNG GIẢ LẬP");
  s.addText("MTD lai vòng kín trên topology của bài báo chính", { placeholder: "title" });
  img(s, "demo_emulation_ck.png", 0.5, 1.35, 6.6, 5.4, "emu-img");
  bullets(s, ["Đồ thị THARM Definition 2 của Masud 2025: 8 VM, lối vào A, mục tiêu V8; đúng OS, CVE, host; ASP đổi khi diversity đổi OS.",
    "V1–V7 phát lại lưu lượng test thật của 7 thiết bị N-BaIoT; VM bị chiếm phát đoạn tấn công.",
    "Detector thật của CK1 (V1 hoặc V3) trên mỗi VM → MTD sự kiện (shuffle + diversity); lai = sự kiện + định kỳ T.",
    "Kẻ tấn công: hỗn hợp (10 loại) hoặc NÉ TRÁNH (chỉ flood tcp/udp giả mạo nguồn).",
    "300 lần Monte Carlo mỗi cấu hình, cùng seed; so sánh ở CÙNG số lần MTD."], { x: 7.4, y: 1.4, w: 5.3, h: 5.4, fontSize: 15 });
  notes(s, "ck2design");

  // 8 ---------------------------------------------------------------- CK2 kết quả
  s = content(sec);
  kicker(s, "PHẦN 3 · CK2 · KẾT QUẢ");
  s.addText("Có detector: chiếm mục tiêu ít hơn với ít lần MTD hơn", { placeholder: "title" });
  img(s, "fig_ck2_asr_vs_cost.png", 0.4, 1.35, 8.6, 3.3, "asr-fig");
  const P = (att, name) => D.ck2.policies.find((r) => r.attacker === att && r.policy === name) || {};
  const S = (att, name) => D.ck2.same.find((r) => r.attacker === att && r.policy === name) || {};
  const rows2 = [["Kẻ tấn công", "Không MTD", "Lai V1 T=60", "Lai V3 T=60", "Time-based cùng số MTD"]];
  for (const [att, lbl] of [["mixed", "Hỗn hợp"], ["evasive", "Né tránh"]]) {
    rows2.push([lbl, f(P(att, "none").asr), `${f(P(att, "hybrid V1 T=60").asr)} (${f(P(att, "hybrid V1 T=60").moves_per_100, 1)} MTD)`,
      `${f(P(att, "hybrid V3 T=60").asr)} (${f(P(att, "hybrid V3 T=60").moves_per_100, 1)} MTD)`, f(S(att, "hybrid V3 T=60").asr_time_same_moves)]);
  }
  table(s, rows2, { x: 0.6, y: 4.85, w: 8.3, colW: [1.5, 1.4, 1.9, 1.9, 1.6], fontSize: 12, rowH: 0.42 });
  text(s, "ASR = tỉ lệ lần chạy kẻ tấn công chiếm được V8 trong 400 bước; MTD/100 bước trong ngoặc.", { x: 0.6, y: 6.2, w: 8.3, h: 0.5, fontSize: 12, italic: true, color: C.accent4 });
  const ev3 = S("evasive", "hybrid V3 T=60"), ev1 = P("evasive", "hybrid V1 T=60"), ev3p = P("evasive", "hybrid V3 T=60");
  stat(s, 9.3, 1.45, 3.4, (ev3.rel_reduction >= 0 ? "−" : "+") + pct(Math.abs(ev3.rel_reduction)), "ASR lai V3 so với time-based cùng số MTD (né tránh)", HEX.accent1, "c1");
  stat(s, 9.3, 3.1, 3.4, `${f(ev1.exposure_per_100, 0)} → ${f(ev3p.exposure_per_100, 0)}`, "VM-bước bị chiếm /100 bước: lai V1 → lai V3 (né tránh)", HEX.accent5, "c2");
  notes(s, "ck2res");

  // 9 ---------------------------------------------------------------- CK2 vết thời gian
  s = content(sec);
  kicker(s, "PHẦN 3 · CK2 · MỘT LẦN CHẠY CỤ THỂ");
  s.addText("Kẻ tấn công né tránh: V1 không thấy, V3 thấy và đuổi ra", { placeholder: "title" });
  img(s, "fig_ck2_trace.png", 0.5, 1.35, 12.3, 5.3, "trace");
  notes(s, "ck2trace");

  // 10 --------------------------------------------------------------- CK3
  sec = section("4. CK3 học liên kết");
  s = content(sec);
  kicker(s, "PHẦN 4 · CK3 · HỌC LIÊN KẾT (9 GATEWAY, 5 SEED)");
  s.addText("Học liên kết: không gom dữ liệu, chống được client độc hại?", { placeholder: "title" });
  img(s, "fig_ck3_fl_macro_f1.png", 0.4, 1.35, 7.4, 3.6, "fl-fig");
  const c3 = D.ck3.central;
  const dl = (g, a) => (D.ck3.delta.find((r) => r.aggregator === g && r.attack === a) || {}).delta_mean;
  const sv = (g, a) => (D.ck3.summary.find((r) => r.aggregator === g && r.attack === a) || {}).best_val_median;
  const vr = sv("fedavg", "boost") / sv("fedavg", "none");
  stat(s, 8.2, 1.45, 4.5, `${f(c3.fedavg_none_macro_f1_9)} vs ${f(c3.centralized_macro_f1_9)}`, "macro-F1 FedAvg vs tập trung (cùng kiến trúc)", HEX.accent1, "f1");
  bullets(s, [`Đầu độc dữ liệu: FedAvg Δ ${sgn(dl("fedavg", "data"))} · median Δ ${sgn(dl("median", "data"))} · trimmed Δ ${sgn(dl("trimmed", "data"))}`,
    `Khuếch đại ×9: FedAvg Δ ${sgn(dl("fedavg", "boost"))} · median Δ ${sgn(dl("median", "boost"))} · trimmed Δ ${sgn(dl("trimmed", "boost"))}`,
    `Nhưng val loss FedAvg khi khuếch đại tăng ~${vr >= 1e6 ? (vr / 1e6).toFixed(0) + " triệu" : vr >= 1e3 ? (vr / 1e3).toFixed(0) + " nghìn" : vr.toFixed(0)} lần: model bị phá hủy, macro-F1 phía client không phản ánh (ngưỡng cục bộ bù)`,
    "Scaler + ngưỡng cục bộ tại client; chỉ trọng số AE (≈ 144 KB) đi qua mạng mỗi vòng."], { x: 8.2, y: 3.0, w: 4.5, h: 3.9, fontSize: 13 });
  text(s, "Δ = thay đổi macro-F1 của 8 client trung thực so với cùng cách gộp khi không tấn công.", { x: 0.6, y: 5.2, w: 7.3, h: 0.5, fontSize: 12, italic: true, color: C.accent4 });
  notes(s, "ck3");

  // 11 --------------------------------------------------------------- hệ thống
  sec = section("5. Kết luận");
  s = content(sec);
  kicker(s, "PHẦN 5 · HỆ THỐNG DEMO NÂNG CẤP");
  s.addText("Hệ thống 4 tầng: gói V3, API mô phỏng MTD, dashboard", { placeholder: "title" });
  img(s, "demo_dashboard_ck.png", 0.5, 1.35, 7.0, 5.4, "dash");
  const tiers = [[fa.FaBrain, "AI", "Gói V3: model int8 + scaler + meta (SHA-256, khối nr)", HEX.accent1],
    [fa.FaServer, "Backend", "AE hoặc NR theo từng gói; /api/emulation chạy MTD vòng kín", HEX.accent5],
    [fa.FaDatabase, "Database", "Cảnh báo, MTD ghi rõ lý do kích hoạt AE / NR", HEX.accent2],
    [fa.FaDisplay, "Frontend", "Biểu đồ AE/NR, mạng giả lập từng bước, bảng CK1–CK3", HEX.accent3]];
  for (let i = 0; i < 4; i++) {
    const y = 1.45 + i * 1.12;
    await iconCircle(s, tiers[i][0], 7.8, y, 0.65, tiers[i][3], "t" + i);
    text(s, tiers[i][1], { x: 8.6, y: y - 0.04, w: 4.2, h: 0.35, fontSize: 16, bold: true, color: C.text2 });
    text(s, tiers[i][2], { x: 8.6, y: y + 0.3, w: 4.2, h: 0.7, fontSize: 13 });
  }
  text(s, `${D.n_tests} test tự động đều qua`, { x: 7.8, y: 6.1, w: 4.9, h: 0.4, fontSize: 13, italic: true, color: C.accent4 });
  notes(s, "system");

  // 12 --------------------------------------------------------------- tiêu chí
  s = content(sec);
  kicker(s, "PHẦN 5 · ĐỐI CHIẾU TIÊU CHÍ CHỐT TRƯỚC");
  const npass = D.crit.filter((r) => r.pass).length;
  s.addText(`Đạt ${npass}/${D.crit.length} mục tiêu chí – không chỉnh sau khi có kết quả`, { placeholder: "title" });
  const rows = [["Mã", "Tiêu chí", "Kết quả đo", ""]];
  for (const r of D.crit) rows.push([r.RQ, r.short || r.criterion, r.value_short || r.value, r.pass ? "ĐẠT" : "KHÔNG"]);
  s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: String(c), options: { bold: i === 0 || j === 3, fontSize: i === 0 ? 12 : 10.5,
    color: i === 0 ? HEX.lt1 : (j === 3 ? (c === "ĐẠT" ? HEX.accent6 : HEX.accent3) : HEX.dk1),
    fill: { color: i === 0 ? HEX.accent1 : (i % 2 ? "FFFFFF" : HEX.lt2) } } }))),
  { x: 0.6, y: 1.4, w: 12.1, colW: [1.2, 4.0, 5.9, 1.0], border: { type: "solid", pt: 0.5, color: "D0DAE0" }, valign: "middle", margin: 0.05 });
  notes(s, "criteria");

  // 13 --------------------------------------------------------------- kết luận
  s = content(sec);
  kicker(s, "PHẦN 5 · KẾT LUẬN, HẠN CHẾ, HƯỚNG TIẾP");
  s.addText("Kết luận", { placeholder: "title" });
  card(s, 0.6, 1.4, 6.0, 5.3, HEX.lt2, "k1");
  text(s, "Đã làm được", { x: 0.85, y: 1.55, w: 5.5, h: 0.45, fontSize: 18, bold: true, color: C.text2 });
  bullets(s, D.concl.done, { x: 0.85, y: 2.05, w: 5.55, h: 4.5, fontSize: 14 });
  card(s, 6.8, 1.4, 5.9, 5.3, HEX.lt2, "k2");
  text(s, "Hạn chế → hướng tiếp", { x: 7.05, y: 1.55, w: 5.4, h: 0.45, fontSize: 18, bold: true, color: C.text2 });
  bullets(s, D.concl.limits, { x: 7.05, y: 2.05, w: 5.45, h: 4.5, fontSize: 14 });
  notes(s, "conclusion");

  // ---------------------------------------------------------------- phụ lục
  sec = section("Phụ lục");
  s = content(sec);
  kicker(s, "PHỤ LỤC A · CK1 THEO THIẾT BỊ (TB 5 SEED)");
  s.addText("CK1 theo thiết bị: recall tcp/udp, FPR, macro-F1", { placeholder: "title" });
  const ra = [["Thiết bị", "tcp V1", "tcp V3", "udp V3", "FPR V1", "FPR NR", "FPR V3", "macro-F1 V3", "k*"]];
  for (const d of dv) ra.push([d.dev, f(d.tcp_v1), f(d.tcp_v3), f(d.udp_v3), f(d.fpr_v1, 4), f(d.fpr_nr, 4), f(d.fpr_v3, 4), f(d.f1_v3, 4), D.ck1.fresh.k[d.dev]]);
  table(s, ra, { x: 0.6, y: 1.4, w: 12.1, fontSize: 12, rowH: 0.45 });
  s = content(sec);
  kicker(s, "PHỤ LỤC B · CK1 ABLATION CỬA SỔ n VÀ CÁC CẤU HÌNH KHÁC");
  s.addText("Ablation n và mọi cấu hình CK1", { placeholder: "title" });
  const rb = [["n", "k* TB", "TPR", "FPR", "macro-F1"]];
  for (const a of D.ck1.ablation) rb.push([a.n, f(a.k, 1), f(a.tpr, 4), f(a.fpr, 4), f(a.macro_f1, 4)]);
  table(s, rb, { x: 0.6, y: 1.4, w: 5.0, fontSize: 12, rowH: 0.42 });
  const rc = [["Cấu hình", "Tham số", "macro-F1", "TPR", "FPR"]];
  for (const k of ["B0", "B0+NR", "V1", "V1int8", "IF", "IF+NR", "NR", "V4", "V4int8", "V4int8+NR", "V1int8+NR"]) {
    const r = K[k];
    rc.push([r.label, r.params === null ? "–" : Math.round(r.params).toLocaleString("en-US"), f(r.macro_f1, 4), f(r.tpr, 4), f(r.fpr, 4)]);
  }
  table(s, rc, { x: 6.0, y: 1.4, w: 6.7, colW: [2.5, 1.0, 1.1, 1.0, 1.1], fontSize: 11, rowH: 0.38 });
  s = content(sec);
  kicker(s, "PHỤ LỤC C · CK2 SO VỚI TIME-BASED CÙNG SỐ MTD");
  s.addText("CK2: các chính sách có detector so với time-based", { placeholder: "title" });
  const rd = [["Kẻ tấn công", "Chính sách", "MTD/100", "ASR", "ASR time cùng MTD", "Giảm", "Lộ diện/100"]];
  for (const r of D.ck2.same) rd.push([r.attacker === "mixed" ? "hỗn hợp" : "né tránh", r.policy, f(r.moves_per_100, 2), f(r.asr), f(r.asr_time_same_moves), pct(r.rel_reduction), f(r.exposure_per_100, 1)]);
  table(s, rd, { x: 0.6, y: 1.35, w: 12.1, fontSize: 10.5, rowH: 0.3 });
  s = content(sec);
  kicker(s, "PHỤ LỤC D · CK3 ĐẦY ĐỦ");
  s.addText("CK3: 3 cách gộp × 3 kịch bản (5 seed)", { placeholder: "title" });
  const lg = { fedavg: "FedAvg", median: "Median", trimmed: "Trimmed" }, la = { none: "không", data: "đầu độc dữ liệu", boost: "khuếch đại ×9" };
  const re = [["Gộp", "Tấn công", "macro-F1 8 client", "TPR", "FPR", "Client độc hại", "Vòng"]];
  for (const r of D.ck3.summary) re.push([lg[r.aggregator], la[r.attack], `${f(r.honest_macro_f1_mean, 4)} ± ${f(r.honest_macro_f1_ci95, 3)}`, f(r.honest_tpr_mean), f(r.honest_fpr_mean, 4), f(r.malicious_client_macro_f1), f(r.rounds_mean, 1)]);
  table(s, re, { x: 0.6, y: 1.4, w: 12.1, fontSize: 12, rowH: 0.45 });
  s = content(sec);
  kicker(s, "PHỤ LỤC E · TÁI LẬP");
  s.addText("Chạy lại toàn bộ (thư mục DT043-CK/src)", { placeholder: "title" });
  text(s, ["powershell -ExecutionPolicy Bypass -File run_all.ps1",
    ".venv\\Scripts\\python ai/scripts/13_ck1_flood.py --workers 3   # CK1",
    ".venv\\Scripts\\python ai/scripts/16_ck2_mtd_emulation.py        # CK2",
    ".venv\\Scripts\\python ai/scripts/17_ck3_fl.py --workers 2       # CK3",
    ".venv\\Scripts\\python ai/scripts/19_ck_criteria.py              # tiêu chí",
    ".venv\\Scripts\\python -m uvicorn backend.app.main:app --port 8000",
    "http://127.0.0.1:8000/?emu=hybrid_V3:evasive"].join("\n"),
  { x: 0.6, y: 1.5, w: 12.1, h: 3.5, fontSize: 15, fontFace: "Consolas" });
  text(s, "Mã nguồn, dữ liệu manifest, cấu hình, seed, log và kết quả mọi lần chạy: https://github.com/thtra04/LAB_AT_BMHTTT (thư mục DT043-CK)",
    { x: 0.6, y: 5.3, w: 12.1, h: 0.8, fontSize: 15 });

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("Đã lưu", OUT);
}

main().catch((e) => { console.error(e); process.exit(1); });
