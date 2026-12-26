"""CK3 vòng 2 – học liên kết 9 client, đánh giá bằng hệ V3 (AE liên kết HOẶC bộ đếm nguồn mới NR cục bộ).

Khác vòng 1 (fl.py), lý do ở tailieu/docs/quy_trinh_vong2.md:
- Huấn luyện bằng npnet (NumPy, đã đối chiếu với Keras); siêu tham số giữ nguyên: Adam 1e-3 làm mới mỗi vòng, lô 256,
  1 epoch cục bộ, tối đa 40 vòng, patience 6, chọn vòng tốt nhất theo val loss benign của client trung thực.
- Mỗi (seed, vòng, client) có dòng số ngẫu nhiên riêng → client trung thực làm y hệt nhau ở mọi kịch bản, Δ do tấn công
  không lẫn nhiễu huấn luyện.
"""
from __future__ import annotations

import time

import numpy as np

from . import cache_v2
from .ck_v2 import code_hash
from .fl import AGGREGATORS, evaluate_client
from .models import count_params, layer_dims
from .npnet import DenseAE

EXTRA = ("fl.py", "fl_v2.py", "npnet.py", "cache_v2.py")


def combine(thetas: list[np.ndarray], weights: list[float], how: str, trim: int = 1) -> np.ndarray:
    """Gộp các vector trọng số phẳng (cùng công thức với fl.aggregate)."""
    if how not in AGGREGATORS:
        raise ValueError(f"aggregator không hợp lệ: {how}")
    st = np.stack(thetas).astype(np.float64)
    if how == "fedavg":
        w = np.asarray(weights, np.float64)
        return (w / w.sum() @ st).astype(np.float32)
    if how == "median":
        return np.median(st, axis=0).astype(np.float32)
    if 2 * trim >= len(st):
        raise ValueError("trim quá lớn so với số client")
    return np.sort(st, axis=0)[trim:len(st) - trim].mean(axis=0).astype(np.float32)


def train_fl(clients: dict, cfg: dict, seed: int, aggregator: str, attacker=None, rounds: int = 40, patience: int = 6,
             local_epochs: int = 1, hidden="meidan", log=None):
    """clients: {tên: DeviceData}. attacker: None hoặc đối tượng có .name và .update(global_theta, sizes, rng) → (theta, n)."""
    t = cfg["train"]
    dims = layer_dims(next(iter(clients.values())).train.shape[1], hidden)
    net = DenseAE(dims, np.random.default_rng([seed, 0]))
    g = net.theta.copy()
    sizes = {d: len(c.train) for d, c in clients.items()}
    honest = [d for d in clients if attacker is None or d != attacker.name]
    n_opt = {d: len(clients[d].opt) for d in honest}
    hist, best = [], (np.inf, g, 0)
    for r in range(1, rounds + 1):
        t0 = time.perf_counter()
        ups, ws = [], []
        for i, (d, c) in enumerate(clients.items()):
            rng = np.random.default_rng([seed, r, i])
            if attacker is not None and d == attacker.name:
                th, n = attacker.update(g, sizes, rng)
            else:
                net.theta[:] = g
                net.reset_optimizer()
                for _ in range(local_epochs):
                    net.epoch(c.train, t["lr"], t["batch_size"], rng)
                th, n = net.theta.copy(), sizes[d]
            ups.append(th)
            ws.append(n)
        g = combine(ups, ws, aggregator)
        net.theta[:] = g
        val = sum(float(net.score(clients[d].opt).mean()) * n_opt[d] for d in honest) / sum(n_opt.values())
        hist.append({"round": r, "val_loss": val, "round_time_s": time.perf_counter() - t0})
        if log:
            log(f"vòng {r}: val={val:.4f} ({hist[-1]['round_time_s']:.1f}s)")
        if val < best[0]:
            best = (val, g.copy(), r)
        elif r - best[2] >= patience:
            break
    net.theta[:] = best[1]
    return net, hist, best, dims, sizes


def evaluate_all(net: DenseAE, cfg: dict, devices: list[str]) -> dict:
    return {d: evaluate_client(cache_v2.load(cfg, d), net.score, cfg, nr=True) for d in devices}


# ----------------------------------------------------------------------------- client độc hại
class DataPoison:
    """S1 – đầu độc dữ liệu: huấn luyện ĐÚNG quy trình nhưng trộn toàn bộ lưu lượng tấn công của thiết bị vào tập train.

    Số mẫu khai báo trung thực; thiết bị nhiễm bot phát rất nhiều gói nên tự nhiên chiếm trọng số lớn trong FedAvg.
    """

    def __init__(self, dd, cfg: dict, hidden="meidan", local_epochs: int = 1):
        self.name, self.t, self.epochs = dd.device, cfg["train"], local_epochs
        self.x = np.vstack([dd.train] + [np.asarray(v) for k, v in dd.test.items() if k != "benign"])
        self.net = DenseAE(layer_dims(self.x.shape[1], hidden))

    def update(self, g, sizes, rng):
        self.net.theta[:] = g
        self.net.reset_optimizer()
        for _ in range(self.epochs):
            self.net.epoch(self.x, self.t["lr"], self.t["batch_size"], rng)
        return self.net.theta.copy(), len(self.x)


class EvasionReplace:
    """S2 – đầu độc model để né phát hiện: thay model chung (γ = Σn/n_m, Bagdasaryan 2020) bằng model có đầu ra luôn
    hướng về tâm cụm lưu lượng tấn công của chính thiết bị độc hại (W = 0, bias lớp ra = scale × tâm cụm; chính thức dùng scale = 1, mức nhẹ nhất đã thử).

    Khi đó benign (gần gốc tọa độ) có sai số LỚN → ngưỡng cục bộ tr* bị đẩy cao, còn gói tấn công nằm gần đầu ra hơn nên
    sai số thấp hơn ngưỡng. Kẻ tấn công chỉ cần dữ liệu của chính mình và khai báo số mẫu trung thực.
    """

    def __init__(self, dd, cfg: dict, hidden="meidan", scale: float = 1.0):
        self.name = dd.device
        att = [np.asarray(v[::20], np.float64).mean(axis=0) for k, v in dd.test.items() if k != "benign"]
        net = DenseAE(layer_dims(dd.train.shape[1], hidden))
        net.b[-1][:] = scale * np.mean(att, axis=0)
        self.target = net.theta.copy()

    def update(self, g, sizes, rng):
        gamma = sum(sizes.values()) / sizes[self.name]
        return (g + np.float32(gamma) * (self.target - g)), sizes[self.name]


ATTACKS = {"none": None, "data": DataPoison, "evade": EvasionReplace}
MALICIOUS = "Provision_PT_737E_Security_Camera"      # như vòng 1


def run_fl_r2(cfg: dict, seed: int, aggregator: str, attack: str) -> dict:
    """Một lần chạy FL vòng 2 → dict cùng cấu trúc với fl.run_fl (mỗi client có 'window' = AE, 'window_nr' = hệ V3)."""
    if attack not in ATTACKS:
        raise ValueError(f"attack không hợp lệ: {attack}")
    t0, version = time.time(), code_hash(cfg, EXTRA)
    devs = list(cfg["devices"])
    clients = {d: cache_v2.load(cfg, d, test=False) for d in devs}
    attacker = ATTACKS[attack](cache_v2.load(cfg, MALICIOUS), cfg) if ATTACKS[attack] else None
    net, hist, best, dims, sizes = train_fl(clients, cfg, seed, aggregator, attacker)
    if isinstance(attacker, DataPoison):
        sizes = {**sizes, MALICIOUS: len(attacker.x)}
    per_dev = evaluate_all(net, cfg, devs)
    for d in devs:
        per_dev[d]["malicious"] = attacker is not None and d == MALICIOUS
    nbytes = int(net.size * 4)
    return {"exp": "CK3r2", "seed": seed, "aggregator": aggregator, "attack": attack, "malicious_designated": MALICIOUS,
            "code_hash": version, "train_sizes": sizes, "rounds_run": len(hist), "best_round": best[2], "best_val": best[0],
            "history": hist, "params": count_params(dims), "bytes_per_model": nbytes,
            "comm_bytes_total": nbytes * 2 * len(devs) * len(hist), "wall_s": time.time() - t0, "per_device": per_dev}
