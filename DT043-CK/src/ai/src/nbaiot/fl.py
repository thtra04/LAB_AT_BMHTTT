"""CK3 – Học liên kết (federated learning) cho AE phát hiện botnet: 9 thiết bị = 9 client.

- Dữ liệu thô KHÔNG rời client: mỗi client tự fit z-scaler trên DStrn của mình (per-device normalization),
  tự huấn luyện cục bộ, tự chọn ngưỡng tr* và ws* trên DSopt của mình; máy chủ chỉ nhận trọng số.
- Gộp: FedAvg (trung bình theo số mẫu), median theo tọa độ, trimmed-mean theo tọa độ (bỏ β lớn nhất/nhỏ nhất).
- Client độc hại (tùy chọn):
  * 'data'  – đầu độc dữ liệu: trộn lưu lượng tấn công của chính thiết bị đó vào tập huấn luyện cục bộ
              (để model chung học tái tạo cả tấn công → bỏ sót ở các client khác);
  * 'boost' – đầu độc model: như 'data' rồi khuếch đại cập nhật ×boost và khai báo số mẫu lớn
              (thay thế model, kiểu Bagdasaryan et al. 2020).
  Vòng 2 (v2) sửa hai kịch bản trên, tham số suy từ lý thuyết/dữ liệu chứ không dò theo kết quả:
  * 'volume'  – đầu độc dữ liệu với TOÀN BỘ lưu lượng tấn công mà thiết bị nhiễm có (tỉ lệ tự nhiên, không lấy mẫu
                xuống bằng benign như 'data'); số mẫu khai báo trung thực;
  * 'replace' – đầu độc model: cùng dữ liệu như 'volume', rồi thay thế model ĐÚNG công thức γ = Σn/n_m (w_m·γ = 1).
                Bản 'boost' khai man số mẫu (w_m = 0,5) rồi nhân 9 → vọt quá 4,5 lần, làm model hỏng thay vì bị thay thế.
- `nr=True`: đánh giá thêm hệ V3 tại client (AE liên kết HOẶC bộ đếm nguồn mới NR cục bộ, k = n/2).
"""
from __future__ import annotations

import time

import numpy as np

from .ck_v2 import code_hash
from .novelty import DEFAULT_N, aligned_decisions, evaluate_decisions, fresh_flags, fresh_threshold_scaled
from .pipeline import DeviceData, decide, load_split
from .metrics import evaluate_segments, ranking_metrics

AGGREGATORS = ("fedavg", "median", "trimmed")
ATTACKS = ("none", "data", "boost", "volume", "replace")


# ----------------------------------------------------------------------------- gộp
def aggregate(updates: list[list[np.ndarray]], weights: list[float], how: str, trim: int = 1) -> list[np.ndarray]:
    """updates: danh sách (theo client) các danh sách tensor trọng số. Trả về trọng số gộp."""
    if how not in AGGREGATORS:
        raise ValueError(f"aggregator không hợp lệ: {how}")
    if not updates:
        raise ValueError("không có cập nhật nào")
    n_layers = len(updates[0])
    if any(len(u) != n_layers for u in updates):
        raise ValueError("các client gửi số tensor khác nhau")
    out = []
    w = np.asarray(weights, dtype=np.float64)
    if (w < 0).any() or w.sum() <= 0:
        raise ValueError("trọng số client không hợp lệ")
    w = w / w.sum()
    for i in range(n_layers):
        st = np.stack([np.asarray(u[i], dtype=np.float64) for u in updates])
        if how == "fedavg":
            out.append(np.tensordot(w, st, axes=1).astype(np.float32))
        elif how == "median":
            out.append(np.median(st, axis=0).astype(np.float32))
        else:
            k = len(updates)
            if 2 * trim >= k:
                raise ValueError("trim quá lớn so với số client")
            s = np.sort(st, axis=0)
            out.append(s[trim:k - trim].mean(axis=0).astype(np.float32))
    return out


# ----------------------------------------------------------------------------- client
def poison_train(dd: DeviceData, frac: float | None, rng: np.random.Generator) -> np.ndarray:
    """Tập huấn luyện của client đầu độc: benign DStrn + lưu lượng tấn công (tỉ lệ frac so với benign; None = tất cả)."""
    att = [v for k, v in dd.test.items() if k != "benign" and len(v)]
    if frac is None:
        x = np.vstack([dd.train] + att)
        return x[rng.permutation(len(x))]
    n_att = int(round(frac * len(dd.train)))
    per = max(1, n_att // max(1, len(att)))
    picks = [a[rng.choice(len(a), size=min(per, len(a)), replace=False)] for a in att]
    x = np.vstack([dd.train] + picks)
    return x[rng.permutation(len(x))]


def optimizer_resetter(model):
    """Trả về hàm khôi phục optimizer về trạng thái ban đầu (iteration = 0, moment = 0) nhưng GIỮ learning_rate.

    Lưu ý: optimizer.variables của Keras 3 chứa cả `learning_rate` – gán 0 cho mọi biến sẽ làm model không học.
    """
    model.optimizer.build(model.trainable_variables)
    init = [np.array(v.numpy()) for v in model.optimizer.variables]

    def reset() -> None:
        for v, v0 in zip(model.optimizer.variables, init):
            v.assign(v0)
    return reset


def evaluate_client(full: DeviceData, scorer, cfg: dict, nr: bool) -> dict:
    """Ngưỡng/ws* cục bộ trên DSopt của client rồi đánh giá trên test cục bộ; nr=True thêm 'window_nr' (AE HOẶC NR)."""
    opt_s = scorer(full.opt)
    test_s = {k: scorer(v) for k, v in full.test.items()}
    thr, ws, opt_fpr = decide(cfg, opt_s)
    out = {"thr": thr, "ws": ws, "opt_fpr": opt_fpr, "window": evaluate_segments(test_s, thr, ws),
           **ranking_metrics(test_s)}
    if nr:
        n, k = DEFAULT_N, DEFAULT_N // 2
        thr_f, grid = fresh_threshold_scaled(full.scaler), max(ws, n)
        out["window_nr"] = evaluate_decisions(
            {s: aligned_decisions(v > thr, ws, fresh_flags(full.test[s], thr_f), n, k, "or", grid=grid)
             for s, v in test_s.items()}, offset=grid - 1)
    return out


def keras_scorer(model):
    def scorer(x):
        rec = model.predict(x, batch_size=8192, verbose=0)
        return np.mean((rec.astype(np.float64) - x) ** 2, axis=1)
    return scorer


def run_central(cfg: dict, seed: int, nr: bool = True) -> dict:
    """Mốc tập trung: huấn luyện lại đúng E2_shared_pdnorm của giữa kỳ (cùng thứ tự RNG), đánh giá thêm AE+NR."""
    from .pipeline import make_and_train
    from .seed import set_seed

    set_seed(seed, cfg.get("threads"))
    t0, version = time.time(), code_hash(cfg, ("fl.py",))
    devs, parts = list(cfg["devices"]), {}
    for d in devs:
        dd = load_split(cfg, d, seed)
        dd.test, dd.raw_train = {}, None
        parts[d] = dd
    x_tr = np.vstack([parts[d].train for d in devs])
    x_op = np.vstack([parts[d].opt for d in devs])
    x_tr = x_tr[np.random.default_rng(seed).permutation(len(x_tr))]
    scorer, _, info = make_and_train(cfg, x_tr, x_op, seed)
    per_dev = {d: evaluate_client(load_split(cfg, d, seed, scaler=parts[d].scaler), scorer, cfg, nr) for d in devs}
    return {"exp": "CK3", "seed": seed, "aggregator": "central", "attack": "none", "malicious": None,
            "code_hash": version, "epochs_run": info["epochs_run"], "wall_s": time.time() - t0, "per_device": per_dev}


def run_fl(cfg: dict, seed: int, aggregator: str = "fedavg", attack: str = "none", malicious: str | None = None,
           rounds: int = 40, local_epochs: int = 1, patience: int = 6, poison_frac: float = 1.0,
           boost: float = 9.0, hidden="meidan", nr: bool = False, log=print) -> dict:
    """Huấn luyện liên kết rồi đánh giá từng client trên test cục bộ (giống hệt quy trình giữa kỳ)."""
    import keras

    from .models import build_autoencoder, count_params, layer_dims
    from .seed import set_seed

    if attack not in ATTACKS:
        raise ValueError(f"attack không hợp lệ: {attack}")
    if attack != "none" and malicious is None:
        raise ValueError("cần chỉ rõ client độc hại")
    set_seed(seed, cfg.get("threads"))
    t_start, version = time.time(), code_hash(cfg, ("fl.py",))
    devs = list(cfg["devices"])
    rng = np.random.default_rng(seed)

    # dữ liệu cục bộ: giữ train/opt; test chỉ nạp khi cần (client độc hại cần mẫu tấn công để đầu độc)
    clients: dict[str, DeviceData] = {}
    for d in devs:
        dd = load_split(cfg, d, seed)
        if attack != "none" and d == malicious:
            dd.train = poison_train(dd, None if attack in ("volume", "replace") else poison_frac, rng)
        dd.test, dd.raw_train = {}, None
        clients[d] = dd
    sizes = {d: len(clients[d].train) for d in devs}

    dim = clients[devs[0]].train.shape[1]
    model = build_autoencoder(dim, hidden, "relu")
    t = cfg["train"]
    model.compile(optimizer=keras.optimizers.Adam(t["lr"]), loss="mse")
    reset_opt = optimizer_resetter(model)
    global_w = [w.copy() for w in model.get_weights()]
    history, best = [], (np.inf, None, 0)
    bytes_per_model = int(sum(w.size for w in global_w) * 4)

    for r in range(1, rounds + 1):
        tr0 = time.perf_counter()
        updates, weights = [], []
        for d in devs:
            model.set_weights(global_w)
            reset_opt()                                  # Adam "mới" mỗi client mỗi vòng (không biên dịch lại)
            model.fit(clients[d].train, clients[d].train, epochs=local_epochs, batch_size=t["batch_size"],
                      shuffle=True, verbose=0)
            w = model.get_weights()
            n_k = sizes[d]
            if attack == "boost" and d == malicious:
                w = [g + boost * (x - g) for g, x in zip(global_w, w)]
                n_k = sum(sizes.values())   # khai man số mẫu để chiếm trọng số FedAvg
            elif attack == "replace" and d == malicious:
                gamma = sum(sizes.values()) / n_k   # w_m·γ = 1 → model gộp ≈ model của kẻ tấn công
                w = [g + gamma * (x - g) for g, x in zip(global_w, w)]
            updates.append(w)
            weights.append(n_k)
        global_w = aggregate(updates, weights, aggregator)
        # mất mát kiểm định: mỗi client trung thực tự tính trên DSopt của mình, máy chủ lấy trung bình theo số mẫu
        model.set_weights(global_w)
        vals = {d: float(model.evaluate(clients[d].opt, clients[d].opt, batch_size=8192, verbose=0))
                for d in devs if not (attack != "none" and d == malicious)}
        tot = sum(len(clients[d].opt) for d in vals)
        val = sum(vals[d] * len(clients[d].opt) for d in vals) / tot
        history.append({"round": r, "val_loss": val, "round_time_s": time.perf_counter() - tr0})
        if val < best[0]:
            best = (val, [w.copy() for w in global_w], r)
        elif r - best[2] >= patience:
            break
    model.set_weights(best[1])
    log(f"  FL {aggregator}/{attack} seed={seed}: {len(history)} vòng, tốt nhất vòng {best[2]} (val={best[0]:.4f})")

    # đánh giá cục bộ tại từng client
    per_dev = {}
    for d in devs:
        full = load_split(cfg, d, seed, scaler=clients[d].scaler)
        per_dev[d] = {**evaluate_client(full, keras_scorer(model), cfg, nr), "malicious": d == malicious}
        del full
    dims = layer_dims(dim, hidden)
    n_rounds = len(history)
    return {"exp": "CK3", "seed": seed, "aggregator": aggregator, "attack": attack, "malicious": malicious,
            "code_hash": version, "local_epochs": local_epochs, "train_sizes": sizes, "rounds_run": n_rounds, "best_round": best[2], "best_val": best[0], "history": history,
            "params": count_params(dims), "bytes_per_model": bytes_per_model,
            "comm_bytes_total": bytes_per_model * 2 * len(devs) * n_rounds,
            "wall_s": time.time() - t_start, "per_device": per_dev}
