// Frontend DT043 – gọi REST API của backend, không dùng thư viện ngoài.
const $ = (s) => document.querySelector(s);
const fmt = (v, d = 4) => {
  if (v === null || v === undefined || v === "") return "–";
  const n = Number(v);
  if (Number.isInteger(n)) return n.toLocaleString("en-US");
  return Math.abs(n) >= 1000 ? n.toFixed(0) : n.toPrecision(d);
};
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

async function api(path, opts = {}) {
  const r = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts });
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(body.detail ? JSON.stringify(body.detail) : r.statusText);
  return body;
}

function fill(table, rows) {
  $(table + " tbody").innerHTML = rows.join("") || `<tr><td colspan="9" class="sub">Chưa có dữ liệu</td></tr>`;
}

async function loadHealth() {
  try {
    const h = await api("/api/health");
    $("#health").textContent = `API OK · ${h.models_loaded} model`;
    $("#health").className = "pill ok";
  } catch (e) {
    $("#health").textContent = "Mất kết nối API";
    $("#health").className = "pill bad";
  }
}

async function loadDevices() {
  const ds = await api("/api/devices");
  fill("#devices", ds.map((d) => `<tr><td>${esc(d.name)}</td><td>${esc(d.device_type)}</td>
    <td>${esc(d.variant ?? "–")} ${esc(d.quant_mode ?? "")}</td><td class="num">${d.size_bytes ? (d.size_bytes / 1024).toFixed(1) + " KB" : "–"}</td>
    <td class="num">${fmt(d.threshold)}</td><td class="num">${d.window_size ?? "–"}</td><td class="num">${d.open_alerts}</td></tr>`));
  const sel = $("#r-device");
  if (!sel.options.length) {
    ds.filter((d) => d.model_id).forEach((d) => sel.add(new Option(d.name, d.name)));
  }
}

async function loadAlerts() {
  const as = await api("/api/alerts?limit=50");
  fill("#alerts", as.map((a) => `<tr><td>${a.id}</td><td>${esc(a.device)}</td><td>${esc(a.source)}</td>
    <td class="sev-${a.severity}">${a.severity}</td><td class="num">${(a.alarm_ratio * 100).toFixed(1)}%</td>
    <td>${a.status === "open" ? "mở" : "đã xác nhận"}</td>
    <td>${a.status === "open" ? `<button class="link" data-ack="${a.id}">Xác nhận</button>` : ""}</td></tr>`));
}

async function loadMtd() {
  const ms = await api("/api/mtd/actions?limit=50");
  fill("#mtd", ms.map((m) => `<tr><td>${m.id}</td><td>${esc(m.device)}</td><td>${m.technique}</td>
    <td>${m.trigger_kind === "event" ? "sự kiện" : "chu kỳ"}</td><td>${esc(m.detail)}</td></tr>`));
}

const EXP_NOTES = {
  r2: "Vòng 2 (26/12/2026): ngưỡng không đổi, đạt 7/7 mục. Làm sau khi đã thấy kết quả vòng 1 nên không phải kiểm chứng độc lập.",
  r1: "Vòng 1 (07/12/2026): theo tiêu chí chốt trước khi chạy, đạt 3/7 mục.",
  gk: "Bài giữa kỳ: đạt 1/6 tiêu chí.",
};

async function loadExperiments() {
  const which = $("#exp-which").value;
  $("#exp-note").textContent = EXP_NOTES[which === "gk" ? "gk" : which.endsWith("r2") ? "r2" : "r1"];
  const rows = await api("/api/experiments?which=" + which);
  $("#experiments thead").innerHTML = "";
  if (!rows.length) return fill("#experiments", []);
  const cols = Object.keys(rows[0]);
  $("#experiments thead").innerHTML = "<tr>" + cols.map((c) => `<th>${esc(c)}</th>`).join("") + "</tr>";
  fill("#experiments", rows.map((r) => "<tr>" + cols.map((c) =>
    typeof r[c] === "number" ? `<td class="num">${fmt(r[c])}</td>` : `<td>${esc(r[c])}</td>`).join("") + "</tr>"));
}

function drawChart(res) {
  const cv = $("#chart");
  const dpr = window.devicePixelRatio || 1;
  const W = cv.clientWidth, H = 260;
  cv.width = W * dpr; cv.height = H * dpr;
  const ctx = cv.getContext("2d");
  ctx.scale(dpr, dpr);
  const css = getComputedStyle(document.documentElement);
  const pad = { l: 48, r: 10, t: 10, b: 22 };
  const vals = res.mse.map((v) => Math.log10(Math.max(v, 1e-6)));
  const thr = Math.log10(Math.max(res.threshold, 1e-6));
  const lo = Math.min(thr, ...vals) - 0.3, hi = Math.max(thr, ...vals) + 0.3;
  const x = (i) => pad.l + (i / Math.max(vals.length - 1, 1)) * (W - pad.l - pad.r);
  const y = (v) => pad.t + (1 - (v - lo) / (hi - lo)) * (H - pad.t - pad.b);
  ctx.clearRect(0, 0, W, H);
  const bw = Math.max(1, x(1) - x(0)), bh = H - pad.t - pad.b;
  ctx.fillStyle = css.getPropertyValue("--alarm");
  res.alarms.forEach((a, i) => { if (a) ctx.fillRect(x(i), pad.t, bw, bh / 2); });
  if (res.nr_alarms) {
    ctx.fillStyle = css.getPropertyValue("--nr");
    res.nr_alarms.forEach((a, i) => { if (a) ctx.fillRect(x(i), pad.t + bh / 2, bw, bh / 2); });
  }
  ctx.fillStyle = css.getPropertyValue("--muted"); ctx.font = "11px system-ui";
  for (let p = Math.ceil(lo); p <= Math.floor(hi); p++) {
    ctx.fillText("1e" + p, 6, y(p) + 4);
    ctx.strokeStyle = css.getPropertyValue("--border"); ctx.beginPath(); ctx.moveTo(pad.l, y(p)); ctx.lineTo(W - pad.r, y(p)); ctx.stroke();
  }
  ctx.strokeStyle = css.getPropertyValue("--mse"); ctx.lineWidth = 1.2; ctx.beginPath();
  vals.forEach((v, i) => (i ? ctx.lineTo(x(i), y(v)) : ctx.moveTo(x(i), y(v)))); ctx.stroke();
  ctx.strokeStyle = css.getPropertyValue("--thr"); ctx.setLineDash([6, 4]); ctx.beginPath();
  ctx.moveTo(pad.l, y(thr)); ctx.lineTo(W - pad.r, y(thr)); ctx.stroke(); ctx.setLineDash([]);
  ctx.fillText(`mẫu (bước ${res.step})`, W - 110, H - 6);
}

$("#replay-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const q = new URLSearchParams({ segment: $("#r-segment").value, n: $("#r-n").value, offset: $("#r-offset").value });
  $("#replay-summary").textContent = "Đang chạy…";
  try {
    const r = await api(`/api/replay/${encodeURIComponent($("#r-device").value)}?${q}`, { method: "POST" });
    const pct = (100 * r.n_alarm_windows / Math.max(r.n_windows, 1)).toFixed(1);
    $("#replay-summary").innerHTML = `<span>Mẫu: <b>${r.n_samples}</b></span><span>Mẫu vượt ngưỡng: <b>${r.n_flagged}</b></span>
      <span>Cửa sổ cảnh báo: <b>${r.n_alarm_windows}/${r.n_windows} (${pct}%)</b></span>
      <span>tr* = <b>${fmt(r.threshold)}</b>, ws* = <b>${r.window_size}</b></span>
      ${r.n_alarm_nr !== null && r.n_alarm_nr !== undefined ? `<span>Gói nguồn mới: <b>${r.n_fresh}</b> · cảnh báo AE <b>${r.n_alarm_ae}</b> · NR <b>${r.n_alarm_nr}</b> (n=${r.nr_n}, k*=${r.nr_k})</span>` : ""}
      <span>Suy luận: <b>${r.infer_us_per_sample.toFixed(2)} µs/mẫu</b></span>
      <span>${r.alert_id ? `<b class="sev-high">Đã tạo cảnh báo #${r.alert_id} (${esc(r.alarm_reason ?? "AE")}) + ${r.mtd_action_ids.length} hành động MTD</b>` : "Không có cảnh báo"}</span>`;
    drawChart(r);
    await Promise.all([loadAlerts(), loadMtd(), loadDevices()]);
  } catch (e) {
    $("#replay-summary").textContent = "Lỗi: " + e.message;
  }
});

$("#alerts").addEventListener("click", async (ev) => {
  const id = ev.target.dataset.ack;
  if (!id) return;
  await api(`/api/alerts/${id}/ack`, { method: "POST" });
  await Promise.all([loadAlerts(), loadDevices()]);
});

$("#tick").addEventListener("click", async () => { await api("/api/mtd/tick", { method: "POST" }); loadMtd(); });
$("#exp-which").addEventListener("change", loadExperiments);

// ------------------------------------------------------------------ CK2: mạng giả lập + MTD vòng kín
const SVGNS = "http://www.w3.org/2000/svg";
const COLS = { A: 55, H1: 200, H2: 370, H3: 540, H4: 720 };
const SHORT = { Danmini_Doorbell: "Danmini", Ecobee_Thermostat: "Ecobee", Philips_B120N10_Baby_Monitor: "Philips",
  Provision_PT_737E_Security_Camera: "Prov.737E", Provision_PT_838_Security_Camera: "Prov.838",
  SimpleHome_XCS7_1002_WHT_Security_Camera: "SH.1002", SimpleHome_XCS7_1003_WHT_Security_Camera: "SH.1003" };
const EMU = { data: null, i: 0, timer: null };

function el(tag, attrs = {}, parent) {
  const e = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (parent) parent.appendChild(e);
  return e;
}

function graphAt(i) {
  const tl = EMU.data.timeline;
  for (let j = i; j >= 0; j--) if (tl[j].graph) return tl[j].graph;
  return tl[0].graph;
}

function positions(g) {
  const by = {};
  Object.keys(g.host).sort().forEach((v) => { (by[g.host[v]] ||= []).push(v); });
  const pos = { A: [COLS.A, 165] };
  for (const [h, vs] of Object.entries(by)) {
    const gap = 260 / Math.max(vs.length, 1);
    vs.forEach((v, k) => { pos[v] = [COLS[h] ?? 790, 60 + gap * (k + 0.5)]; });
  }
  return pos;
}

function drawEmu(i) {
  const d = EMU.data, svg = $("#emu-svg");
  if (!d) return;
  EMU.i = i;
  const rec = d.timeline[i], g = graphAt(i), pos = positions(g);
  const fh = new Set(rec.fh_after ?? rec.fh ?? []), alarm = new Set(rec.alarm ?? []);
  const down = new Set(rec.down ?? []), mtd = new Set((rec.mtd ?? []).map((m) => m[0]));
  svg.innerHTML = "";
  el("defs", {}, svg).innerHTML = `<marker id="arr" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="currentColor"/></marker>`;
  ["H1", "H2", "H3", "H4"].forEach((h) => {
    el("rect", { x: COLS[h] - 65, y: 34, width: 130, height: 286, rx: 8, class: "col-box" }, svg);
    el("text", { x: COLS[h], y: 26, class: "col-label" }, svg).textContent = "Host " + h;
  });
  el("text", { x: COLS.A, y: 26, class: "col-label" }, svg).textContent = "Internet";
  for (const [u, v] of g.edges) {
    if (!pos[u] || !pos[v]) continue;
    const [x1, y1] = pos[u], [x2, y2] = pos[v];
    const L = Math.hypot(x2 - x1, y2 - y1) || 1, r = 24;
    const hot = (u === "A" || fh.has(u)) && (fh.has(v) || (rec.win && v === "V8"));
    el("line", { x1: x1 + (x2 - x1) * r / L, y1: y1 + (y2 - y1) * r / L, x2: x2 - (x2 - x1) * r / L,
      y2: y2 - (y2 - y1) * r / L, class: "edge" + (hot ? " hot" : ""), "marker-end": "url(#arr)",
      style: `color: var(${hot ? "--pwn" : "--edge"})` }, svg);
  }
  const ga = el("g", { class: "vm", transform: `translate(${pos.A[0]},${pos.A[1]})` }, svg);
  el("circle", { r: 20, class: "entry" }, ga);
  el("text", { y: 4 }, ga).textContent = "A";
  for (const v of Object.keys(g.host).sort()) {
    const cls = ["vm", fh.has(v) || (rec.win && v === "V8") ? "pwn" : "", down.has(v) ? "down" : "",
      alarm.has(v) ? "alarm" : "", mtd.has(v) ? "mtd" : "", v === "V8" ? "target" : ""].join(" ");
    const gv = el("g", { class: cls, transform: `translate(${pos[v][0]},${pos[v][1]})` }, svg);
    el("circle", { r: 26, class: "ring" }, gv);
    el("circle", { r: 20, class: "body" }, gv);
    el("text", { y: 4 }, gv).textContent = v;
    el("text", { y: 34, class: "sub" }, gv).textContent = (SHORT[d.vm_device[v]] ?? (v === "V8" ? "CSDL" : "")) + " · " + (g.os[v] ?? "").replace("Windows 11", "Win11");
  }
  if (rec.win) el("text", { x: 430, y: 50, class: "win" }, svg).textContent = `Kẻ tấn công chiếm V8 ở bước ${rec.t}`;
  $("#e-step").value = i;
  $("#emu-step").textContent = rec.t < 0 ? "Trạng thái ban đầu" :
    `Bước ${rec.t} · bị chiếm: ${[...fh].join(", ") || "–"} · cảnh báo: ${[...alarm].join(", ") || "–"}`;
  document.querySelectorAll("#emu-log li").forEach((li) => li.classList.toggle("cur", Number(li.dataset.i) === i));
  const cur = document.querySelector(`#emu-log li[data-i="${i}"]`);
  if (cur) cur.scrollIntoView({ block: "nearest" });
}

function emuLog() {
  const items = [];
  EMU.data.timeline.forEach((r, i) => {
    const ev = [];
    if (r.new && r.new.length) ev.push(`chiếm ${r.new.join(", ")}`);
    (r.mtd ?? []).forEach(([v, k]) => ev.push(`MTD ${k === "event" ? "sự kiện" : "chu kỳ"} → ${v}`));
    if (r.win) ev.push("<b>V8 bị chiếm</b>");
    if (ev.length) items.push(`<li data-i="${i}"><button class="link" data-step="${i}">t=${r.t}</button> ${ev.join(" · ")}</li>`);
  });
  $("#emu-log").innerHTML = items.join("") || "<li>Không có sự kiện</li>";
}

$("#emu-log").addEventListener("click", (ev) => { const s = ev.target.dataset.step; if (s) { stopPlay(); drawEmu(Number(s)); } });
$("#e-step").addEventListener("input", (ev) => { stopPlay(); drawEmu(Number(ev.target.value)); });

function stopPlay() { clearInterval(EMU.timer); EMU.timer = null; $("#e-play").textContent = "▶ Phát"; }
$("#e-play").addEventListener("click", () => {
  if (!EMU.data) return;
  if (EMU.timer) return stopPlay();
  if (EMU.i >= EMU.data.timeline.length - 1) EMU.i = 0;
  $("#e-play").textContent = "⏸ Dừng";
  EMU.timer = setInterval(() => {
    if (EMU.i >= EMU.data.timeline.length - 1) return stopPlay();
    drawEmu(EMU.i + 1);
  }, 120);
});

$("#emu-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  stopPlay();
  const q = new URLSearchParams({ policy: $("#e-policy").value, attacker: $("#e-attacker").value,
    period: $("#e-period").value, technique: $("#e-tech").value, seed: $("#e-seed").value });
  $("#emu-summary").textContent = "Đang mô phỏng…";
  try {
    const d = await api("/api/emulation?" + q);
    EMU.data = d;
    const s = d.summary;
    $("#emu-summary").innerHTML = `<span>Kết quả: <b class="${s.success ? "sev-high" : ""}">${s.success ? "V8 bị chiếm ở bước " + s.t_target : "giữ được V8 trong " + d.horizon + " bước"}</b></span>
      <span>MTD: <b>${s.moves}</b> (sự kiện ${s.event_moves}, chu kỳ ${s.time_moves}, vô ích ${s.wasted_moves})</span>
      <span>Lộ diện: <b>${s.exposure_vm_steps}</b> VM·bước</span>
      <span>Trễ phát hiện TB: <b>${s.detect_delay_mean === null || Number.isNaN(s.detect_delay_mean) ? "–" : fmt(s.detect_delay_mean, 3) + " bước"}</b></span>`;
    $("#e-step").max = d.timeline.length - 1;
    emuLog();
    drawEmu(0);
  } catch (e) {
    $("#emu-summary").textContent = "Lỗi: " + e.message;
  }
});

(async () => {
  await loadHealth();
  await Promise.all([loadDevices(), loadAlerts(), loadMtd(), loadExperiments()]);
  // ?replay=<thiết bị>:<segment>[:n] → tự phát lại khi mở trang (tiện cho demo/quay video)
  const params = new URLSearchParams(location.search);
  // ?emu=<chính sách>:<kẻ tấn công>[:seed] → tự chạy mô phỏng CK2 và phát
  const emu = params.get("emu");
  if (emu) {
    const [pol, att, seed] = emu.split(":");
    $("#e-policy").value = pol || "hybrid_V3";
    if (att) $("#e-attacker").value = att;
    if (seed) $("#e-seed").value = seed;
    $("#emu-form").requestSubmit();
  }
  const auto = params.get("replay");
  if (auto) {
    const [dev, seg, n] = auto.split(":");
    $("#r-device").value = dev;
    $("#r-segment").value = seg || "benign";
    if (n) $("#r-n").value = n;
    $("#replay-form").requestSubmit();
  }
})();
