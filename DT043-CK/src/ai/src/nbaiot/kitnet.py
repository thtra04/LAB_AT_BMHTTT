"""CK1 – V4 'KitNET-lite': tổ hợp autoencoder nhỏ theo nhóm đặc trưng tương quan (lấy cảm hứng từ KitNET,
Mirsky et al., NDSS 2018 – chính là bộ trích đặc trưng AfterImage mà N-BaIoT dùng).

1. Nhóm đặc trưng: phân cụm phân cấp (average linkage) trên khoảng cách 1 - |tương quan| tính trên DStrn,
   tách đệ quy theo cây cho tới khi mỗi nhóm ≤ m đặc trưng (m = 10 như KitNET).
2. Tầng tổ hợp: mỗi nhóm g đặc trưng có một AE g → ceil(0.75 g) → g. Gói chung thành MỘT model Keras
   (đầu vào đã hoán vị để các nhóm liền nhau) → xuất được một file TFLite int8.
3. Tầng đầu ra: AE nhỏ k → ceil(0.75 k) → k trên vector log-RMSE (đã chuẩn hóa) của k nhóm; điểm bất thường
   = MSE tái tạo của tầng này. Tầng đầu ra rất nhỏ nên chạy bằng numpy float32.
"""
from __future__ import annotations

import math
import time

import numpy as np

EPS = 1e-6


# ----------------------------------------------------------------------------- nhóm đặc trưng
def feature_groups(x: np.ndarray, m: int = 10) -> list[list[int]]:
    """Chia cột của x thành các nhóm ≤ m cột theo cây phân cụm tương quan. Mỗi cột thuộc đúng một nhóm."""
    from scipy.cluster.hierarchy import linkage, to_tree
    from scipy.spatial.distance import squareform

    if m < 1:
        raise ValueError("m phải ≥ 1")
    x = np.asarray(x, dtype=np.float64)
    d = x.shape[1]
    if d <= m:
        return [list(range(d))]
    with np.errstate(invalid="ignore", divide="ignore"):
        corr = np.corrcoef(x, rowvar=False)
    corr = np.nan_to_num(corr, nan=0.0)          # cột hằng → coi như không tương quan
    dist = np.clip(1.0 - np.abs(corr), 0.0, 1.0)
    np.fill_diagonal(dist, 0.0)
    dist = (dist + dist.T) / 2
    tree = to_tree(linkage(squareform(dist, checks=False), method="average"))

    groups: list[list[int]] = []

    def rec(node) -> None:
        if node.get_count() <= m:
            groups.append(sorted(node.pre_order()))
        else:
            rec(node.get_left())
            rec(node.get_right())

    rec(tree)
    return groups


def hidden_size(g: int, ratio: float = 0.75) -> int:
    return max(1, math.ceil(ratio * g))


def count_params(groups: list[list[int]], ratio: float = 0.75) -> dict:
    ens = sum(len(g) * hidden_size(len(g), ratio) * 2 + hidden_size(len(g), ratio) + len(g) for g in groups)
    k = len(groups)
    h2 = hidden_size(k, ratio)
    out = 2 * k * h2 + h2 + k
    macs = sum(2 * len(g) * hidden_size(len(g), ratio) for g in groups) + 2 * k * h2
    return {"ensemble": ens, "output": out, "total": ens + out, "macs": macs, "n_groups": k}


# ----------------------------------------------------------------------------- model
_COLSLICE = None


def _slice_layer():
    """Lớp cắt cột (đăng ký serializable một lần cho cả process)."""
    global _COLSLICE
    if _COLSLICE is not None:
        return _COLSLICE
    import keras

    @keras.saving.register_keras_serializable(package="nbaiot")
    class ColSlice(keras.layers.Layer):
        def __init__(self, start: int, stop: int, **kw):
            super().__init__(**kw)
            self.start, self.stop = int(start), int(stop)

        def call(self, x):
            return x[:, self.start:self.stop]

        def get_config(self):
            return {**super().get_config(), "start": self.start, "stop": self.stop}

    _COLSLICE = ColSlice
    return ColSlice


def build_ensemble(groups: list[list[int]], ratio: float = 0.75):
    """Model Keras: vào = đặc trưng đã hoán vị theo nhóm (liền nhau), ra = tái tạo cùng thứ tự."""
    import keras

    ColSlice = _slice_layer()
    d = sum(len(g) for g in groups)
    inp = keras.Input(shape=(d,), name="x")
    outs, start = [], 0
    for i, g in enumerate(groups):
        n = len(g)
        s = ColSlice(start, start + n, name=f"slice_{i}")(inp)
        h = keras.layers.Dense(hidden_size(n, ratio), activation="relu", name=f"g{i}_enc")(s)
        outs.append(keras.layers.Dense(n, activation=None, name=f"g{i}_dec")(h))
        start += n
    out = keras.layers.Concatenate(name="recon")(outs) if len(outs) > 1 else outs[0]
    return keras.Model(inp, out, name="kitnet_lite_ensemble")


def group_rmse(x_perm: np.ndarray, recon: np.ndarray, bounds: list[tuple[int, int]]) -> np.ndarray:
    err = (np.asarray(recon, dtype=np.float64) - np.asarray(x_perm, dtype=np.float64)) ** 2
    return np.stack([np.sqrt(err[:, a:b].mean(axis=1)) for a, b in bounds], axis=1)


class OutputLayer:
    """AE k → h → k (ReLU) trên log-RMSE đã chuẩn hóa; huấn luyện bằng Keras, suy luận bằng numpy."""

    def __init__(self):
        self.mu = self.sd = None
        self.w: list[np.ndarray] = []

    def _z(self, rmse: np.ndarray) -> np.ndarray:
        return ((np.log(rmse + EPS) - self.mu) / self.sd).astype(np.float32)

    def fit(self, rmse_tr: np.ndarray, rmse_op: np.ndarray, train_cfg: dict, ratio: float = 0.75) -> dict:
        import keras

        lt = np.log(rmse_tr + EPS)
        self.mu, sd = lt.mean(axis=0), lt.std(axis=0)
        self.sd = np.where(sd < 1e-8, 1.0, sd)
        ztr, zop = self._z(rmse_tr), self._z(rmse_op)
        k = ztr.shape[1]
        inp = keras.Input(shape=(k,))
        h = keras.layers.Dense(hidden_size(k, ratio), activation="relu")(inp)
        model = keras.Model(inp, keras.layers.Dense(k)(h))
        model.compile(optimizer=keras.optimizers.Adam(train_cfg["lr"]), loss="mse")
        es = keras.callbacks.EarlyStopping(monitor="val_loss", patience=train_cfg["patience"],
                                           restore_best_weights=True)
        hist = model.fit(ztr, ztr, validation_data=(zop, zop), epochs=train_cfg["max_epochs"],
                         batch_size=train_cfg["batch_size"], shuffle=True, callbacks=[es], verbose=0)
        self.w = [np.asarray(v, dtype=np.float32) for v in model.get_weights()]
        return {"epochs_run": len(hist.history["loss"])}

    def score(self, rmse: np.ndarray) -> np.ndarray:
        z = self._z(rmse)
        w1, b1, w2, b2 = self.w
        rec = np.maximum(z @ w1 + b1, 0.0) @ w2 + b2
        return np.mean((rec.astype(np.float64) - z) ** 2, axis=1)

    def to_dict(self) -> dict:
        return {"mu": self.mu.tolist(), "sd": self.sd.tolist(), "w": [w.tolist() for w in self.w]}


class KitNETLite:
    def __init__(self, groups: list[list[int]], ratio: float = 0.75):
        self.groups = groups
        self.ratio = ratio
        self.perm = np.array([c for g in groups for c in g], dtype=np.int64)
        b, s = [], 0
        for g in groups:
            b.append((s, s + len(g)))
            s += len(g)
        self.bounds = b
        self.ensemble = None
        self.out = OutputLayer()

    def permute(self, x: np.ndarray) -> np.ndarray:
        return np.ascontiguousarray(np.asarray(x)[:, self.perm], dtype=np.float32)

    def fit(self, x_tr: np.ndarray, x_op: np.ndarray, train_cfg: dict) -> dict:
        import keras

        t0 = time.perf_counter()
        xtr, xop = self.permute(x_tr), self.permute(x_op)
        self.ensemble = build_ensemble(self.groups, self.ratio)
        self.ensemble.compile(optimizer=keras.optimizers.Adam(train_cfg["lr"]), loss="mse")
        es = keras.callbacks.EarlyStopping(monitor="val_loss", patience=train_cfg["patience"],
                                           restore_best_weights=True)
        hist = self.ensemble.fit(xtr, xtr, validation_data=(xop, xop), epochs=train_cfg["max_epochs"],
                                 batch_size=train_cfg["batch_size"], shuffle=True, callbacks=[es], verbose=0)
        r_tr = self.group_rmse_keras(xtr)
        r_op = self.group_rmse_keras(xop)
        info2 = self.out.fit(r_tr, r_op, train_cfg, self.ratio)
        return {"train_time_s": time.perf_counter() - t0, "epochs_run": len(hist.history["loss"]),
                "output_epochs_run": info2["epochs_run"]}

    def group_rmse_keras(self, x_perm: np.ndarray) -> np.ndarray:
        rec = self.ensemble.predict(x_perm, batch_size=8192, verbose=0)
        return group_rmse(x_perm, rec, self.bounds)

    def score(self, x: np.ndarray, runner=None) -> np.ndarray:
        """Điểm bất thường. runner: TFLiteRunner của tầng tổ hợp (int8) – None thì dùng Keras fp32."""
        xp = self.permute(x)
        rec = runner.predict(xp) if runner is not None else self.ensemble.predict(xp, batch_size=8192, verbose=0)
        return self.out.score(group_rmse(xp, rec, self.bounds))
