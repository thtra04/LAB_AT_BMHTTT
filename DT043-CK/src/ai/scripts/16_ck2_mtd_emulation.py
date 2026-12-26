"""CK2 – MTD lai vòng kín trên mạng giả lập (topology THARM của bài báo chính + lưu lượng N-BaIoT phát lại +
bộ phát hiện thật của CK1). Monte Carlo R lần chạy mỗi cấu hình, cùng chuỗi seed cho mọi chính sách.

Chạy (sau 13_ck1_flood.py, cần điểm seed 42):
  python ai/scripts/16_ck2_mtd_emulation.py            # R = 300
  python ai/scripts/16_ck2_mtd_emulation.py --runs 50  # thử nhanh
  python ai/scripts/16_ck2_mtd_emulation.py --ck1 CK1r2   # vòng 2: bộ phát hiện V3 của vòng 2, ghi ra ck2r2_* (không đè ck2_*)
Đầu ra: results/tables/ck2_*.csv, results/figures/fig_ck2_*.png, results/ck2_emulation.log
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ai" / "src"))

from nbaiot.mtd.emulation import VM_DEVICE, EmuConfig, Policy, load_streams, run_episode, save_bundle  # noqa: E402

TAB, FIG = ROOT / "results" / "tables", ROOT / "results" / "figures"
TIME_PERIODS = (1, 2, 3, 5, 8, 12, 20, 35, 60, 100)
_STREAMS = None


def policies() -> list[Policy]:
    p = [Policy("none")]
    p += [Policy(f"time T={t}", period=t) for t in TIME_PERIODS]
    p += [Policy(f"time-central T={t}", period=t, target_rule="central") for t in (5, 20)]
    for det in ("V1", "V3"):
        p.append(Policy(f"event {det}", detector=det))
        p += [Policy(f"hybrid {det} T={t}", period=t, detector=det) for t in (20, 60)]
    p += [Policy(f"hybrid V3 T=60 [{tech}]", period=60, detector="V3", technique=tech) for tech in ("S", "D")]
    return p


def _dirs(ck1: str) -> tuple[Path, Path]:
    return ROOT / "results" / "scores" / ck1, ROOT / "results" / "raw" / ck1


def _init(batch: int, ck1: str) -> None:
    global _STREAMS
    _STREAMS = load_streams(*_dirs(ck1), batch=batch)


def _job(args) -> dict:
    pol, cfg, attacker, runs = args
    rows = [run_episode(_STREAMS, pol, cfg, np.random.default_rng([2026, i]), attacker) for i in range(runs)]
    df = pd.DataFrame(rows)
    n = len(df)
    p = df.success.mean()
    z = 1.96
    den = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / den
    steps = df.steps.mean()
    return {"policy": pol.name, "attacker": attacker, "period": pol.period, "detector": pol.detector or "",
            "technique": pol.technique, "target_rule": pol.target_rule, "runs": n,
            "asr": p, "asr_lo": centre - half, "asr_hi": centre + half,
            "t_target_mean": df.t_target.mean(),
            "moves_per_100": (df.moves / df.steps * 100).mean(),
            "event_moves_per_100": (df.event_moves / df.steps * 100).mean(),
            "wasted_per_100": (df.wasted_moves / df.steps * 100).mean(),
            "down_per_100": (df.down_vm_steps / df.steps * 100).mean(),
            "exposure_per_100": (df.exposure_vm_steps / df.steps * 100).mean(),
            "dwell_mean": df.dwell_mean.mean(), "detect_delay_mean": df.detect_delay_mean.mean(),
            "steps_mean": steps}


def interp_time(curve: pd.DataFrame, moves: float) -> float:
    """ASR của MTD time-based tại cùng số move (nội suy tuyến tính theo log(move))."""
    c = curve.sort_values("moves_per_100")
    x, y = np.log(c.moves_per_100.to_numpy()), c.asr.to_numpy()
    return float(np.interp(np.log(moves), x, y))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=300)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--ck1", default="CK1", choices=("CK1", "CK1v2", "CK1r2"), help="nguồn bộ phát hiện")
    a = ap.parse_args()
    cfg = EmuConfig()
    vmd = dict(VM_DEVICE)
    pre = {"CK1": "ck2_", "CK1v2": "ck2v2_", "CK1r2": "ck2r2_"}[a.ck1]
    TAB.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    log = open(ROOT / "results" / f"{pre}emulation.log", "w", encoding="utf-8")

    def say(*x):
        s = " ".join(str(v) for v in x)
        print(s, flush=True)
        log.write(s + "\n")

    say("Cấu hình:", json.dumps(asdict(cfg)), "| runs =", a.runs, "| VM→thiết bị:", json.dumps(vmd))
    st = load_streams(*_dirs(a.ck1), batch=cfg.batch)
    save_bundle(st, ROOT / "artifacts" / {"CK1": "emulation", "CK1v2": "emulation_v2", "CK1r2": "emulation_r2"}[a.ck1])      # gói bit nén cho backend/dashboard
    conf = [{"vm": v, "device": d, "ws": st[d].ws, "n": st[d].n, "k": st[d].k,
             "confirm_V1": st[d].confirm["V1"], "confirm_V3": st[d].confirm["V3"]} for v, d in vmd.items()]
    pd.DataFrame(conf).to_csv(TAB / f"{pre}detector_config.csv", index=False)
    say(pd.DataFrame(conf).to_string(index=False))

    jobs = [(p, cfg, att, a.runs) for att in ("mixed", "evasive") for p in policies()]
    t0 = time.time()
    with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(cfg.batch, a.ck1)) as ex:
        rows = list(ex.map(_job, jobs))
    df = pd.DataFrame(rows)
    df.to_csv(TAB / f"{pre}policies.csv", index=False)
    say(f"Xong {len(jobs)} cấu hình × {a.runs} lần chạy trong {time.time() - t0:.0f}s")
    say(df[["attacker", "policy", "asr", "asr_lo", "asr_hi", "moves_per_100", "wasted_per_100", "exposure_per_100",
            "dwell_mean", "detect_delay_mean"]].round(3).to_string(index=False))

    # CK-RQ5: so với time-based CÙNG số move
    crit = []
    for att in ("mixed", "evasive"):
        d = df[df.attacker == att]
        curve = d[d.policy.str.match(r"^time T=")]
        for _, r in d[d.detector != ""].iterrows():
            ref = interp_time(curve, r.moves_per_100)
            crit.append({"attacker": att, "policy": r.policy, "moves_per_100": r.moves_per_100, "asr": r.asr,
                         "asr_time_same_moves": ref,
                         "rel_reduction": (ref - r.asr) / ref if ref > 0 else float("nan"),
                         "exposure_per_100": r.exposure_per_100})
    cdf = pd.DataFrame(crit)
    cdf.to_csv(TAB / f"{pre}vs_time_same_budget.csv", index=False)
    say(cdf.round(3).to_string(index=False))

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, att in zip(axes, ("mixed", "evasive")):
        d = df[df.attacker == att]
        c = d[d.policy.str.match(r"^time T=")].sort_values("moves_per_100")
        ax.plot(c.moves_per_100, c.asr, "o-", color="0.45", label="time-based (luân phiên)")
        for _, r in c.iterrows():
            ax.annotate(f"T={r.period}", (r.moves_per_100, r.asr), fontsize=6, xytext=(2, 3), textcoords="offset points")
        sty = {"event V1": ("s", "#d62728"), "event V3": ("s", "#1f77b4"),
               "hybrid V1 T=20": ("^", "#ff7f0e"), "hybrid V1 T=60": ("v", "#ff7f0e"),
               "hybrid V3 T=20": ("^", "#2ca02c"), "hybrid V3 T=60": ("v", "#2ca02c")}
        for name, (mk, col) in sty.items():
            r = d[d.policy == name]
            if len(r):
                ax.errorbar(r.moves_per_100, r.asr, yerr=[r.asr - r.asr_lo, r.asr_hi - r.asr], fmt=mk, color=col,
                            capsize=2, label=name)
        nm = d[d.policy == "none"]
        ax.axhline(float(nm.asr.iloc[0]), ls=":", color="k", lw=0.8, label="không MTD")
        ax.set_xscale("log")
        ax.set_xlabel("Số lần MTD / 100 bước (chi phí)")
        ax.set_title("Kẻ tấn công " + ("hỗn hợp (10 loại)" if att == "mixed" else "né tránh (chỉ tcp/udp giả mạo)"),
                     fontsize=10)
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("Tỉ lệ chiếm được V8 (ASR)")
    axes[1].legend(fontsize=7, loc="upper right")
    fig.tight_layout()
    fig.savefig(FIG / f"fig_{pre}asr_vs_cost.png", dpi=140)
    plt.close(fig)

    # một lần chạy có vết thời gian để minh họa (kẻ tấn công né tránh, V1 vs V3)
    traces = {}
    for det in ("V1", "V3"):
        r = run_episode(st, Policy(f"hybrid {det} T=60", period=60, detector=det), cfg,
                        np.random.default_rng([2026, 7]), "evasive", trace=True)
        traces[det] = r
    (ROOT / "results" / f"{pre}trace_example.json").write_text(json.dumps(traces, indent=1, default=float),
                                                             encoding="utf-8")
    log.close()


if __name__ == "__main__":
    main()
