"""CK2 – MTD lai vòng kín trên mạng giả lập (mô phỏng sự kiện rời rạc, Monte Carlo).

Mạng: đồ thị tấn công 3-layer THARM của bài báo chính (Masud et al. 2025, Definition 2, 8 VM, lối vào A, đích V8)
lấy từ `tharm.py` (đúng CVE, OS, dịch vụ, host của paper). Mỗi VM V1–V7 chạy một cổng IoT của một thiết bị N-BaIoT;
lưu lượng của VM được PHÁT LẠI từ dữ liệu test thật của thiết bị đó: benign khi VM sạch, đoạn tấn công khi VM đã bị
chiếm (bot quét/flood). Bộ phát hiện chạy trên từng VM là bộ phát hiện THẬT đã huấn luyện ở CK1 (điểm V1 int8 và cờ
nguồn mới của seed 42), giữ trạng thái cửa sổ trượt qua ranh giới benign → tấn công như khi chạy thật.

Mỗi bước thời gian (≈ 1 s, B gói/VM):
1. Kẻ tấn công: từ mỗi chỗ đứng (A và các VM đã chiếm) thử khai thác từng VM kề chưa chiếm; thành công với xác suất
   λ·ASP(VM) (ASP theo THARM, đổi khi diversity đổi OS). Chiếm được V8 → kết thúc (tấn công thành công).
2. Lưu lượng + phát hiện trên mỗi VM; cảnh báo mức bước = có ≥ 1 cửa sổ cảnh báo trong bước. MTD chỉ kích hoạt khi
   cảnh báo kéo dài `confirm` bước liên tiếp (confirm chọn trên benign DSopt, giống nguyên tắc chọn ws*).
3. MTD: time-based (luân phiên V1…V7 mỗi T bước) và/hoặc event-based (VM vừa kích hoạt, có cooldown).
   Kỹ thuật: S = shuffle (hoán đổi vị trí với một VM ở host khác – `tharm.swap_positions`, đồ thị đẳng cấu; bot mất chỗ đứng với xác
   suất p_evict_shuffle), D = diversity (đổi OS dự phòng – tái tạo ảnh hệ thống, xóa chỗ đứng), SD = cả hai.
   VM được MTD ngừng phục vụ `downtime` bước (chi phí).

Mọi hằng số thời gian là GIẢ ĐỊNH ghi rõ trong EmuConfig; dùng để so sánh tương đối các chính sách.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import tharm as T

VM_DEVICE = {"V1": "Danmini_Doorbell", "V2": "Ecobee_Thermostat", "V3": "Philips_B120N10_Baby_Monitor",
             "V4": "Provision_PT_737E_Security_Camera", "V5": "Provision_PT_838_Security_Camera",
             "V6": "SimpleHome_XCS7_1002_WHT_Security_Camera", "V7": "SimpleHome_XCS7_1003_WHT_Security_Camera"}
WATCHED = list(VM_DEVICE)
EVASIVE_SEGMENTS = ("gafgyt/tcp", "gafgyt/udp")


@dataclass
class EmuConfig:
    horizon: int = 400            # số bước mỗi lần chạy
    batch: int = 100              # gói/VM/bước
    lam: float = 0.05             # hệ số tốc độ khai thác: xác suất thành công mỗi bước = lam × ASP(VM)
    p_evict_shuffle: float = 0.5  # shuffle làm bot mất chỗ đứng (đứt C2, mất trinh sát) với xác suất này
    downtime: int = 2             # bước ngừng phục vụ sau mỗi MTD
    cooldown: int = 5             # tối thiểu giữa 2 MTD kích hoạt bởi sự kiện trên cùng VM
    switch: int = 20              # bot đổi hoạt động (loại tấn công) sau mỗi `switch` bước
    with_fig3_edge: bool = False  # topology Definition 2 (mặc định) hay thêm cạnh V6→V4 của Hình 3
    vm_device: dict | None = None  # ánh xạ VM→thiết bị; None = VM_DEVICE (thiết kế chốt trước)


@dataclass
class Policy:
    name: str
    period: int = 0               # 0 = không có thành phần time-based
    detector: str | None = None   # None | 'V1' | 'V3'  (thành phần event-based)
    technique: str = "SD"         # 'S' | 'D' | 'SD'
    target_rule: str = "rr"       # time-based: 'rr' luân phiên mọi VM | 'central' VM trung tâm nhất (Eq. 8)


@dataclass
class DeviceStreams:
    """Cờ của bộ phát hiện đã tính sẵn trên dữ liệu thật của một thiết bị (seed 42)."""
    ae: dict[str, np.ndarray]       # 'benign', 'opt', '<tấn công>' → cờ AE (điểm > thr)
    fresh: dict[str, np.ndarray]    # cờ nguồn mới tương ứng
    ws: int
    n: int
    k: int
    confirm: dict[str, int] = field(default_factory=dict)   # detector → số bước xác nhận

    @property
    def attack_segments(self) -> list[str]:
        return [s for s in self.ae if s not in ("benign", "opt")]


class Detector:
    """Bộ phát hiện chạy theo luồng: giữ ws−1 cờ AE và n−1 cờ nguồn mới gần nhất qua các bước."""

    def __init__(self, ds: DeviceStreams, use_nr: bool):
        self.ds, self.use_nr = ds, use_nr
        self.h_ae = np.zeros(ds.ws - 1, dtype=np.int64)
        self.h_fr = np.zeros(ds.n - 1, dtype=np.int64)
        self.streak = 0

    def reset(self):
        self.h_ae[:] = 0
        self.h_fr[:] = 0
        self.streak = 0

    def step(self, ae: np.ndarray, fr: np.ndarray) -> bool:
        ws, n, k = self.ds.ws, self.ds.n, self.ds.k
        a = np.concatenate([self.h_ae, ae.astype(np.int64)])
        c = np.concatenate([[0], np.cumsum(a)])
        alarm = bool(((c[ws:] - c[:-ws]) > ws / 2).any()) if len(a) >= ws else False
        if self.use_nr:
            f = np.concatenate([self.h_fr, fr.astype(np.int64)])
            cf = np.concatenate([[0], np.cumsum(f)])
            alarm = alarm or bool(((cf[n:] - cf[:-n]) >= k).any())
            self.h_fr = f[len(f) - (n - 1):] if n > 1 else self.h_fr
        self.h_ae = a[len(a) - (ws - 1):] if ws > 1 else self.h_ae
        return alarm


def calibrate_confirm(ds: DeviceStreams, use_nr: bool, batch: int, max_c: int = 10) -> int:
    """Số bước cảnh báo liên tiếp tối thiểu để KHÔNG kích hoạt MTD nào trên benign DSopt (chỉ dữ liệu benign)."""
    det = Detector(ds, use_nr)
    ae, fr = ds.ae["opt"], ds.fresh["opt"]
    alarms = [det.step(ae[i:i + batch], fr[i:i + batch]) for i in range(0, len(ae) - batch + 1, batch)]
    longest, run = 0, 0
    for a in alarms:
        run = run + 1 if a else 0
        longest = max(longest, run)
    return int(min(longest + 1, max_c))


class Stream:
    """Con trỏ đọc vòng tròn trên một mảng cờ."""

    def __init__(self, n: int, start: int):
        self.n, self.pos = n, start % max(n, 1)

    def take(self, b: int) -> np.ndarray:
        idx = (self.pos + np.arange(b)) % self.n
        self.pos = (self.pos + b) % self.n
        return idx


def run_episode(streams: dict[str, DeviceStreams], pol: Policy, cfg: EmuConfig, rng: np.random.Generator,
                attacker: str = "mixed", trace: bool = False) -> dict:
    h = T.build(cfg.with_fig3_edge)
    vmd = cfg.vm_device or VM_DEVICE
    entry, target = h.entry, h.target
    use_det = pol.detector is not None
    dets = {v: Detector(streams[vmd[v]], pol.detector == "V3") for v in WATCHED}
    confirm = {v: streams[vmd[v]].confirm.get(pol.detector or "V1", 1) for v in WATCHED}
    benign = {v: Stream(len(streams[vmd[v]].ae["benign"]), int(rng.integers(1 << 30))) for v in WATCHED}
    # khởi động: cho mỗi bộ phát hiện "ấm" bằng benign để cửa sổ đầy
    for v in WATCHED:
        ds = streams[vmd[v]]
        idx = benign[v].take(max(ds.ws, ds.n))
        dets[v].step(ds.ae["benign"][idx], ds.fresh["benign"][idx])
        dets[v].streak = 0
    foothold: set[str] = set()
    since: dict[str, int] = {}
    activity: dict[str, tuple[str, Stream, int]] = {}
    down_until = {v: -1 for v in h.graph.nodes}
    last_event = {v: -10**9 for v in WATCHED}
    rr = 0
    phase = int(rng.integers(pol.period)) if pol.period else 0
    moves = wasted = time_moves = event_moves = down_steps = 0
    exposure = 0
    det_delays, dwell = [], []
    t_win = None
    timeline = []
    graph_changed = [False]

    def snapshot() -> dict:
        return {"edges": sorted([list(e) for e in h.graph.edges]), "host": dict(h.host),
                "os": {v: h.os[v] for v in h.graph.nodes if v in h.os}}

    if trace:
        timeline.append({"t": -1, "graph": snapshot()})

    def apply_mtd(v: str, t: int) -> None:
        nonlocal h, moves, wasted
        moves += 1
        if v not in foothold:
            wasted += 1
        evict = 1.0 if "D" in pol.technique else cfg.p_evict_shuffle
        if v in foothold and rng.random() < evict:
            foothold.discard(v)
            dwell.append(t - since.pop(v))
            activity.pop(v, None)
        if "S" in pol.technique:
            # hoán đổi vị trí với một VM được giám sát ở host khác (đồ thị đẳng cấu – xem tharm.swap_positions)
            others = [w for w in WATCHED if h.host[w] != h.host[v]]
            w = others[int(rng.integers(len(others)))]
            h = T.swap_positions(h, v, w)
            # VM đối tác cũng bị di trú (đổi địa chỉ/vị trí): cùng xác suất mất chỗ đứng và cùng downtime
            if w in foothold and rng.random() < cfg.p_evict_shuffle:
                foothold.discard(w)
                dwell.append(t - since.pop(w))
                activity.pop(w, None)
            down_until[w] = max(down_until[w], t + cfg.downtime)
        if "D" in pol.technique:
            h = T.diversity(h, v)
            dets[v].reset()
            idx = benign[v].take(max(streams[vmd[v]].ws, streams[vmd[v]].n))
            ds = streams[vmd[v]]
            dets[v].step(ds.ae["benign"][idx], ds.fresh["benign"][idx])
            dets[v].streak = 0
        down_until[v] = t + cfg.downtime
        graph_changed[0] = True

    for t in range(cfg.horizon):
        # 1) kẻ tấn công lan rộng
        new = []
        for u in [entry] + sorted(foothold):
            if u in h.graph:
                for w in list(h.graph.successors(u)):
                    if w in foothold or w in new or down_until.get(w, -1) >= t:
                        continue
                    if rng.random() < cfg.lam * h.asp(w):
                        new.append(w)
        for w in new:
            if w == target:
                t_win = t
                break
            foothold.add(w)
            since[w] = t
        if t_win is not None:
            if trace:
                timeline.append({"t": t, "new": sorted(new), "fh": sorted(foothold), "down": [], "alarm": [],
                                 "mtd": [], "win": True})
            break
        exposure += len(foothold)
        # 2) lưu lượng + phát hiện
        triggered, alarmed = [], []
        for v in WATCHED:
            if down_until[v] >= t:
                down_steps += 1
                continue
            ds = streams[vmd[v]]
            if v in foothold:
                act = activity.get(v)
                if act is None or t - act[2] >= cfg.switch:
                    segs = [s for s in ds.attack_segments if s in EVASIVE_SEGMENTS] if attacker == "evasive" \
                        else ds.attack_segments
                    seg = segs[int(rng.integers(len(segs)))]
                    act = (seg, Stream(len(ds.ae[seg]), int(rng.integers(1 << 30))), t)
                    activity[v] = act
                seg, st, _ = act
                idx = st.take(cfg.batch)
            else:
                seg, idx = "benign", benign[v].take(cfg.batch)
            alarm = dets[v].step(ds.ae[seg][idx], ds.fresh[seg][idx])
            if alarm:
                alarmed.append(v)
            dets[v].streak = dets[v].streak + 1 if alarm else 0
            if use_det and dets[v].streak >= confirm[v] and t - last_event[v] >= cfg.cooldown:
                triggered.append(v)
                if v in foothold:
                    det_delays.append(t - since[v])
        # 3) MTD
        fh_before = sorted(foothold)
        acts = []
        for v in triggered:
            last_event[v] = t
            event_moves += 1
            apply_mtd(v, t)
            acts.append([v, "event"])
        if pol.period and (t + phase) % pol.period == 0:
            if pol.target_rule == "central":
                v = h.select_vm()
            else:
                v = WATCHED[rr % len(WATCHED)]
                rr += 1
            time_moves += 1
            apply_mtd(v, t)
            acts.append([v, "time"])
        if trace:
            rec = {"t": t, "new": sorted(new), "fh": fh_before, "fh_after": sorted(foothold),
                   "down": [v for v in WATCHED if down_until[v] >= t and [v, "event"] not in acts
                            and [v, "time"] not in acts],
                   "alarm": alarmed, "mtd": acts}
            if graph_changed[0]:
                rec["graph"] = snapshot()
                graph_changed[0] = False
            timeline.append(rec)
    for v, s in since.items():
        dwell.append((t_win if t_win is not None else cfg.horizon) - s)
    steps = (t_win + 1) if t_win is not None else cfg.horizon
    out = {"success": t_win is not None, "t_target": t_win if t_win is not None else cfg.horizon,
           "steps": steps, "moves": moves, "time_moves": time_moves, "event_moves": event_moves,
           "wasted_moves": wasted, "down_vm_steps": down_steps, "exposure_vm_steps": exposure,
           "dwell_mean": float(np.mean(dwell)) if dwell else 0.0,
           "detect_delay_mean": float(np.mean(det_delays)) if det_delays else float("nan"),
           "n_detected": len(det_delays)}
    if trace:
        out["timeline"] = timeline
    return out


def load_streams(scores_dir, metrics_dir, devices=None, seed: int = 42, batch: int = 100) -> dict[str, DeviceStreams]:
    """Đọc điểm V1 int8 + cờ nguồn mới (CK1, seed 42) và ngưỡng của từng thiết bị → DeviceStreams."""
    import json
    from pathlib import Path

    out = {}
    for dev in devices or VM_DEVICE.values():
        z = np.load(Path(scores_dir) / dev / f"seed{seed}.npz")
        m = json.loads((Path(metrics_dir) / dev / f"seed={seed}" / "metrics.json").read_text(encoding="utf-8"))
        r = m["result"]["V1int8"]
        thr, ws = r["thr"], r["ws"]
        ae, fr = {}, {}
        for key in z.files:
            if key.startswith("fresh__") or key == "opt_fresh":
                continue
            seg = key.replace("__", "/")
            ae[seg] = z[key] > thr
            fr[seg] = z["opt_fresh" if key == "opt" else "fresh__" + key]
        ds = DeviceStreams(ae, fr, int(ws), int(m["nr"]["n"]), int(m["nr"]["k"]))
        ds.confirm = {"V1": calibrate_confirm(ds, False, batch), "V3": calibrate_confirm(ds, True, batch)}
        out[dev] = ds
    return out


# ----------------------------------------------------------------------------- gói nhỏ cho backend/demo
def save_bundle(streams: dict[str, DeviceStreams], out_dir) -> None:
    """Lưu cờ AE + cờ nguồn mới dạng bit nén (np.packbits) → artifacts/emulation/<thiết bị>.npz (~100–300 KB)."""
    import json
    from pathlib import Path

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for dev, ds in streams.items():
        arr = {}
        for seg in ds.ae:
            key = seg.replace("/", "__")
            arr[f"ae__{key}"] = np.packbits(ds.ae[seg])
            arr[f"fr__{key}"] = np.packbits(ds.fresh[seg])
            arr[f"len__{key}"] = np.array([len(ds.ae[seg])])
        np.savez_compressed(out_dir / f"{dev}.npz", **arr)
        (out_dir / f"{dev}.json").write_text(json.dumps({"ws": ds.ws, "n": ds.n, "k": ds.k,
                                                         "confirm": ds.confirm}), encoding="utf-8")


def load_bundle(in_dir) -> dict[str, DeviceStreams]:
    import json
    from pathlib import Path

    out = {}
    for dev in VM_DEVICE.values():
        z = np.load(Path(in_dir) / f"{dev}.npz")
        m = json.loads((Path(in_dir) / f"{dev}.json").read_text(encoding="utf-8"))
        ae, fr = {}, {}
        for key in z.files:
            if key.startswith("len__"):
                seg, n = key[5:].replace("__", "/"), int(z[key][0])
                ae[seg] = np.unpackbits(z["ae__" + key[5:]])[:n].astype(bool)
                fr[seg] = np.unpackbits(z["fr__" + key[5:]])[:n].astype(bool)
        ds = DeviceStreams(ae, fr, int(m["ws"]), int(m["n"]), int(m["k"]))
        ds.confirm = {k: int(v) for k, v in m["confirm"].items()}
        out[dev] = ds
    return out
