"""CK1 – Edge benchmark cho V3 (V1 int8 + NR) và V4 (KitNET-lite int8): đo chi phí THÊM của NR mỗi gói.

Profile edge giả lập như giữa kỳ (P1): 1 luồng TFLite, process ghim vào 1 E-core, batch 1, mỗi cấu hình 1 process.
Vòng đo mỗi gói:
  A  'v1'      : set_tensor + invoke + get_tensor (giống hệt bench giữa kỳ)
  B  'v1+nr'   : A + cập nhật NR (bộ đệm vòng n byte + bộ đếm, Python thuần)
  C  'v1_full' : B + lượng tử hóa đầu vào, giải lượng tử đầu ra, MSE, so ngưỡng (đường đi đầy đủ của một gói)
  D  'v4'      : V4 – invoke tầng tổ hợp int8 + RMSE nhóm + tầng đầu ra (numpy)
Chạy:  python ai/scripts/15_ck1_bench.py [--device Danmini_Doorbell] [--quick]
Vòng 2 (V3 với NR đa số, không đo V4):  python ai/scripts/15_ck1_bench.py --ck1 CK1r2
Đầu ra: results/raw/<ck1>_edge/bench.csv, bench_meta.json
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ai" / "src"))
CORE_POWER_W = 55.0 / 14          # cùng giả định proxy năng lượng với giữa kỳ (i7-13650HX, 55 W / 14 lõi)


class NRState:
    """Trạng thái NR trên edge: bộ đệm vòng n byte (có thể nén còn n bit) + bộ đếm."""
    __slots__ = ("buf", "i", "count", "n", "k", "thr")

    def __init__(self, n: int, k: int, thr: float):
        self.buf, self.i, self.count, self.n, self.k, self.thr = bytearray(n), 0, 0, n, k, thr

    def update(self, v: float) -> bool:
        f = 1 if v < self.thr else 0
        self.count += f - self.buf[self.i]
        self.buf[self.i] = f
        self.i += 1
        if self.i == self.n:
            self.i = 0
        return self.count >= self.k


def child(a) -> None:
    import psutil
    import tensorflow as tf

    from nbaiot.bench import efficiency_cores, rss_mb
    from nbaiot.novelty import FRESH_IDX

    if a.affinity is not None:
        psutil.Process().cpu_affinity([a.affinity])
    proc = psutil.Process()
    mdir = ROOT / "artifacts" / "models" / a.ck1 / a.device
    meta3 = json.loads((mdir / "v3_meta.json").read_text(encoding="utf-8"))
    rng = np.random.default_rng(0)
    x = rng.normal(0, 1, (4096, 115)).astype(np.float32)
    rss0 = rss_mb()
    if a.loop == "v4":
        from nbaiot.kitnet import OutputLayer, group_rmse

        m4 = json.loads((mdir / "v4_meta.json").read_text(encoding="utf-8"))
        perm = np.array([c for g in m4["groups"] for c in g])
        bounds, s = [], 0
        for g in m4["groups"]:
            bounds.append((s, s + len(g)))
            s += len(g)
        out = OutputLayer()
        out.mu, out.sd = np.array(m4["output"]["mu"]), np.array(m4["output"]["sd"])
        out.w = [np.array(w, dtype=np.float32) for w in m4["output"]["w"]]
        blob = (mdir / "v4_ensemble_int8.tflite").read_bytes()
        x = np.ascontiguousarray(x[:, perm])
    else:
        blob = (mdir / "v1_int8.tflite").read_bytes()
    try:
        it = tf.lite.Interpreter(model_content=blob, num_threads=1)
        it.allocate_tensors()
        delegate = "xnnpack"
    except RuntimeError:
        it = tf.lite.Interpreter(model_content=blob, num_threads=1,
                                 experimental_op_resolver_type=tf.lite.experimental.OpResolverType.BUILTIN_WITHOUT_DEFAULT_DELEGATES)
        it.allocate_tensors()
        delegate = "builtin"
    inp, outd = it.get_input_details()[0], it.get_output_details()[0]
    s_in, z_in = inp["quantization"]
    s_out, z_out = outd["quantization"]
    xq = np.clip(np.round(x / s_in + z_in), -128, 127).astype(np.int8)
    nr = NRState(meta3["nr"]["n"], meta3["nr"]["k"], -0.96)   # ngưỡng trong không gian z-score (giá trị đại diện)
    thr = meta3["thr"]
    fresh_col = x[:, FRESH_IDX].tolist() if a.loop != "v4" else None
    rss_loaded = rss_mb()

    def once(j: int) -> None:
        if a.loop == "v1":
            it.set_tensor(inp["index"], xq[j:j + 1])
            it.invoke()
            it.get_tensor(outd["index"])
        elif a.loop == "v1+nr":
            it.set_tensor(inp["index"], xq[j:j + 1])
            it.invoke()
            it.get_tensor(outd["index"])
            nr.update(fresh_col[j])
        elif a.loop == "v1_full":
            xi = x[j:j + 1]
            it.set_tensor(inp["index"], np.clip(np.round(xi / s_in + z_in), -128, 127).astype(np.int8))
            it.invoke()
            y = (it.get_tensor(outd["index"]).astype(np.float32) - z_out) * s_out
            flag = float(((y - xi) ** 2).mean()) > thr
            alarm = nr.update(fresh_col[j]) or flag
            del alarm
        else:  # v4
            it.set_tensor(inp["index"], xq[j:j + 1])
            it.invoke()
            y = (it.get_tensor(outd["index"]).astype(np.float32) - z_out) * s_out
            out.score(group_rmse(x[j:j + 1], y, bounds))

    n = len(x)
    for i in range(a.warmup):
        once(i % n)
    reps, peak = [], rss_loaded
    c0 = proc.cpu_times()
    for _ in range(a.repeats):
        lat = np.empty(a.n_iter)
        for i in range(a.n_iter):
            t = time.perf_counter_ns()
            once(i % n)
            lat[i] = time.perf_counter_ns() - t
        peak = max(peak, rss_mb())
        reps.append([np.percentile(lat, 50), np.percentile(lat, 95), np.percentile(lat, 99), lat.mean()])
    c1 = proc.cpu_times()
    r = np.mean(reps, axis=0) / 1e3
    cpu_us = ((c1.user - c0.user) + (c1.system - c0.system)) / (a.n_iter * a.repeats) * 1e6
    print("RESULT" + json.dumps({"loop": a.loop, "device": a.device, "delegate": delegate,
                                 "p50_us": r[0], "p95_us": r[1], "p99_us": r[2], "mean_us": r[3],
                                 "p95_us_std": float(np.std([x[1] for x in reps]) / 1e3),
                                 "throughput_samples_s": 1e6 / r[3], "cpu_us_per_call": cpu_us,
                                 "energy_proxy_uJ": cpu_us * CORE_POWER_W,
                                 "rss_delta_mb": peak - rss0, "size_bytes": len(blob),
                                 "nr_state_bytes": len(nr.buf) + 3 * 8,
                                 "affinity": a.affinity, "e_cores": efficiency_cores()}))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="Danmini_Doorbell")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--ck1", default="CK1", choices=("CK1", "CK1r2"))
    ap.add_argument("--child", action="store_true")
    ap.add_argument("--loop", default="v1")
    ap.add_argument("--affinity", type=int)
    ap.add_argument("--n-iter", type=int, default=10000)
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--warmup", type=int, default=200)
    a = ap.parse_args()
    if a.child:
        child(a)
        return
    import pandas as pd

    from nbaiot.bench import efficiency_cores

    ec = efficiency_cores()
    pin = ec[-1] if ec else None
    n_iter, rep = (1000, 2) if a.quick else (a.n_iter, a.repeats)
    rows = []
    for rnd in range(2):          # 2 vòng xen kẽ để giảm ảnh hưởng nhiễu nền
        for loop in ("v1", "v1+nr", "v1_full") + (("v4",) if a.ck1 == "CK1" else ()):
            cmd = [sys.executable, __file__, "--child", "--device", a.device, "--ck1", a.ck1, "--loop", loop,
                   "--n-iter", str(n_iter), "--repeats", str(rep)]
            if pin is not None:
                cmd += ["--affinity", str(pin)]
            p = subprocess.run(cmd, capture_output=True, text=True,
                               env={**os.environ, "TF_CPP_MIN_LOG_LEVEL": "3", "PYTHONIOENCODING": "utf-8"})
            line = [x for x in p.stdout.splitlines() if x.startswith("RESULT")]
            if not line:
                print("LỖI", loop, p.stderr[-800:])
                continue
            r = json.loads(line[0][6:])
            r.pop("e_cores", None)
            r["round"] = rnd
            rows.append(r)
            print(f"[{rnd}] {loop:8s} p50={r['p50_us']:.2f}us p95={r['p95_us']:.2f}us thr={r['throughput_samples_s']:.0f}/s "
                  f"E≈{r['energy_proxy_uJ']:.1f}uJ rssΔ={r['rss_delta_mb']:.1f}MB size={r['size_bytes']}B "
                  f"({r['delegate']})", flush=True)
    out = ROOT / "results" / "raw" / f"{a.ck1}_edge"
    out.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(out / ("bench_quick.csv" if a.quick else "bench.csv"), index=False)
    (out / "bench_meta.json").write_text(json.dumps({"device": a.device, "e_cores": ec, "pinned_cpu": pin,
                                                     "core_power_w_assumption": CORE_POWER_W}, indent=2),
                                         encoding="utf-8")


if __name__ == "__main__":
    main()
