"""AE Dense–ReLU (lớp ra tuyến tính) huấn luyện bằng NumPy, cùng công thức với `models.build_autoencoder` + Adam của Keras.

Dùng cho vòng 2 (FL và V4 v2): mạng rất nhỏ nên phần lớn thời gian của Keras là chi phí gọi hàm; bản này nhanh hơn nhiều
lần và mọi trọng số nằm trong MỘT vector phẳng `theta` (gộp FL = phép tính trên vector).
Test `test_npnet_matches_keras` so từng bước cập nhật với Keras.
"""
from __future__ import annotations

import numpy as np

B1, B2, EPS = 0.9, 0.999, 1e-7      # mặc định của keras.optimizers.Adam
TINY = 1e-15                         # nhỏ hơn EPS 10^8 lần → không ảnh hưởng bước cập nhật


class DenseAE:
    def __init__(self, dims: list[int], rng: np.random.Generator | None = None, theta: np.ndarray | None = None):
        self.dims = [int(d) for d in dims]
        self.shapes = [s for a, b in zip(self.dims[:-1], self.dims[1:]) for s in ((a, b), (b,))]
        self.size = sum(int(np.prod(s)) for s in self.shapes)
        self.theta = np.zeros(self.size, np.float32)
        self.g = np.zeros(self.size, np.float32)
        self.W, self.b = self._views(self.theta)
        self.gW, self.gb = self._views(self.g)
        if theta is not None:
            self.theta[:] = theta
        elif rng is not None:                       # Glorot uniform, bias = 0 (mặc định của keras.layers.Dense)
            for w in self.W:
                lim = np.sqrt(6.0 / sum(w.shape))
                w[...] = rng.uniform(-lim, lim, w.shape)
        self.reset_optimizer()

    def _views(self, flat: np.ndarray):
        out, i = [], 0
        for s in self.shapes:
            n = int(np.prod(s))
            out.append(flat[i:i + n].reshape(s))
            i += n
        return out[0::2], out[1::2]

    def reset_optimizer(self) -> None:
        self.m, self.v, self.t = np.zeros_like(self.theta), np.zeros_like(self.theta), 0

    # ------------------------------------------------------------------ xuôi / ngược
    def _forward(self, x: np.ndarray) -> list[np.ndarray]:
        h = [x]
        last = len(self.W) - 1
        for i, (w, b) in enumerate(zip(self.W, self.b)):
            z = h[-1] @ w
            z += b
            if i < last:
                np.maximum(z, 0.0, out=z)
            h.append(z)
        return h

    def predict(self, x: np.ndarray) -> np.ndarray:
        return self._forward(np.asarray(x, np.float32))[-1]

    def backward(self, x: np.ndarray, d_rec) -> float:
        """d_rec(rec) → (loss, dL/d rec). Gradient ghi vào self.g."""
        h = self._forward(x)
        loss, d = d_rec(h[-1])
        for i in range(len(self.W) - 1, -1, -1):
            np.dot(h[i].T, d, out=self.gW[i])
            d.sum(axis=0, out=self.gb[i])
            if i:
                d = d @ self.W[i].T
                d *= h[i] > 0
        return loss

    def adam(self, lr: float) -> None:
        self.t += 1
        g, m, v = self.g, self.m, self.v
        g[np.abs(g) < TINY] = 0.0                   # số denormal làm CPU chậm hàng chục lần; TensorFlow cũng xả về 0
        m += (g - m) * np.float32(1 - B1)
        m[np.abs(m) < TINY] = 0.0
        v += (g * g - v) * np.float32(1 - B2)
        a = lr * np.sqrt(1 - B2 ** self.t) / (1 - B1 ** self.t)
        self.theta -= np.float32(a) * m / (np.sqrt(v) + np.float32(EPS))

    def mse_step(self, x: np.ndarray, lr: float) -> float:
        c = 2.0 / x.size

        def d_rec(rec):
            e = rec - x
            return float((e * e).mean()), e * np.float32(c)
        loss = self.backward(x, d_rec)
        self.adam(lr)
        return loss

    def epoch(self, x: np.ndarray, lr: float, batch: int, rng: np.random.Generator) -> float:
        """Một epoch MSE có xáo trộn; lô cuối có thể ngắn hơn (như keras.fit)."""
        perm, tot = rng.permutation(len(x)), 0.0
        for i in range(0, len(x), batch):
            b = x[perm[i:i + batch]]
            tot += self.mse_step(b, lr) * len(b)
        return tot / len(x)

    # ------------------------------------------------------------------ điểm bất thường
    def score(self, x: np.ndarray, batch: int = 4096) -> np.ndarray:
        """MSE tái tạo từng dòng (float64 như pipeline giữa kỳ)."""
        out = np.empty(len(x), np.float64)
        for i in range(0, len(x), batch):
            b = np.asarray(x[i:i + batch], np.float32)
            e = self.predict(b).astype(np.float64)
            e -= b
            out[i:i + batch] = np.einsum("ij,ij->i", e, e) / b.shape[1]
        return out


def fit_early_stopping(net: DenseAE, x_tr: np.ndarray, x_op: np.ndarray, cfg: dict, rng: np.random.Generator) -> dict:
    """Huấn luyện như keras EarlyStopping(monitor=val_loss, restore_best_weights=True)."""
    best, best_ep, theta = np.inf, 0, net.theta.copy()
    hist = []
    for ep in range(1, cfg["max_epochs"] + 1):
        net.epoch(x_tr, cfg["lr"], cfg["batch_size"], rng)
        val = float(net.score(x_op).mean())
        hist.append(val)
        if val < best:
            best, best_ep, theta = val, ep, net.theta.copy()
        elif ep - best_ep >= cfg["patience"]:
            break
    net.theta[:] = theta
    return {"epochs_run": len(hist), "best_epoch": best_ep, "best_val": best}
