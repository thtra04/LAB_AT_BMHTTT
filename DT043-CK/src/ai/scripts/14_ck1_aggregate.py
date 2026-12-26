"""CK1 – tổng hợp ma trận bắt flood tcp/udp: bảng, kiểm định Wilcoxon (+Holm), ablation cửa sổ NR, kiểm tra tái lập
V1 so với giữa kỳ, hình.

Chạy:  python ai/scripts/14_ck1_aggregate.py
Đầu ra: results/tables/ck1_*.csv, results/figures/fig_ck1_*.png, results/ck1_aggregate.log
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW, TAB, FIG = ROOT / "results" / "raw", ROOT / "results" / "tables", ROOT / "results" / "figures"
CONFIGS = ["B0", "B0+NR", "V1", "V1+NR", "V1int8", "V1int8+NR", "IF", "IF+NR", "NR", "V4", "V4+NR", "V4int8",
           "V4int8+NR"]
LABEL = {"B0": "B0 AE Meidan", "B0+NR": "B0 + NR", "V1": "V1 AE nhẹ", "V1+NR": "V1 + NR",
         "V1int8": "V1 int8", "V1int8+NR": "V3 = V1 int8 + NR", "IF": "B2 Isolation Forest", "IF+NR": "IF + NR",
         "NR": "NR một mình", "V4": "V4 KitNET-lite", "V4+NR": "V4 + NR", "V4int8": "V4 int8",
         "V4int8+NR": "V4 int8 + NR"}
KEYS = ["macro_f1", "tpr", "fpr", "f1_balanced", "mcc", "accuracy"]
LOG = []


def say(*a) -> None:
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def ci95(x) -> float:
    x = np.asarray(x, dtype=float)
    return float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan")


def wilcoxon(a: pd.Series, b: pd.Series, alternative: str) -> dict:
    j = a.index.intersection(b.index)
    d = (a[j] - b[j]).to_numpy()
    if len(j) < 2 or np.allclose(d, 0):
        return {"n": len(j), "mean_diff": float(d.mean()) if len(d) else np.nan, "p": 1.0,
                "wins": int((d > 1e-12).sum()), "ties": int((np.abs(d) <= 1e-12).sum())}
    r = stats.wilcoxon(a[j], b[j], alternative=alternative, zero_method="zsplit")
    return {"n": len(j), "mean_diff": float(d.mean()), "median_diff": float(np.median(d)), "p": float(r.pvalue),
            "wins": int((d > 1e-12).sum()), "ties": int((np.abs(d) <= 1e-12).sum())}


def holm(p: list[float]) -> list[float]:
    order = np.argsort(p)
    adj, run = np.empty(len(p)), 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(p) - rank) * p[i])
        adj[i] = min(1.0, run)
    return adj.tolist()


def load() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, list[dict]]:
    rows, abl, fresh, raw = [], [], [], []
    for f in sorted((RAW / "CK1").glob("*/seed=*/metrics.json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        raw.append(m)
        dev, seed = m["device"], m["seed"]
        for c in CONFIGS + ["V1@midterm_grid"]:
            r = m["result"][c]
            row = {"device": dev, "seed": seed, "config": c, "ws": r.get("ws"), "grid": r.get("grid"),
                   **{k: r[k] for k in KEYS}, "undetected": r.get("undetected_attacks")}
            for att, v in r.get("recall_per_attack", {}).items():
                row[f"rec:{att}"] = v
            for att, v in (r.get("stream_delay_per_attack") or {}).items():
                row[f"delay:{att}"] = np.nan if v is None else v
            mm = m["models"]
            base = c.split("+")[0].replace("@midterm_grid", "")
            pbase = {"V4int8": "V4"}.get(base, base)          # int8 giữ nguyên số tham số của bản fp32
            row["params"] = mm.get(pbase, {}).get("params", np.nan) if base != "NR" else 0
            row["size_bytes"] = mm.get(base, {}).get("size_bytes", np.nan)
            rows.append(row)
        for a in m["result"]["ablation_n"]:
            abl.append({"device": dev, "seed": seed, **a})
        if seed == 42:
            fresh.append({"device": dev, "k": m["nr"]["k"], **{f"fresh:{k}": v for k, v in m["nr"]["fresh_rate"].items()}})
    return pd.DataFrame(rows), pd.DataFrame(abl), pd.DataFrame(fresh), raw


def summary(df: pd.DataFrame) -> pd.DataFrame:
    out = []
    for c in CONFIGS:
        g = df[df.config == c]
        per_seed = g.groupby("seed")[KEYS].mean()
        row = {"config": c, "label": LABEL[c], "n_runs": len(g), "n_seeds": len(per_seed),
               "params": g.params.median() if len(g) else np.nan, "size_bytes": g.size_bytes.median()}
        for k in KEYS:
            row[f"{k}_mean"] = per_seed[k].mean()
            row[f"{k}_std"] = per_seed[k].std(ddof=1)
            row[f"{k}_ci95"] = ci95(per_seed[k])
        for att in ("gafgyt/tcp", "gafgyt/udp"):
            row[f"rec:{att}"] = g[f"rec:{att}"].mean()
        row["ws_mean"] = g.ws.mean()
        out.append(row)
    return pd.DataFrame(out)


def main() -> None:
    TAB.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    df, abl, fresh, raw = load()
    n_runs = df[df.config == "V1"].shape[0]
    say(f"CK1: {n_runs} lần chạy (thiết bị × seed), {df.device.nunique()} thiết bị, seed {sorted(df.seed.unique())}")
    df.to_csv(TAB / "ck1_runs_long.csv", index=False)
    summ = summary(df)
    summ.to_csv(TAB / "ck1_summary_by_config.csv", index=False)
    say(summ[["label", "params", "macro_f1_mean", "macro_f1_ci95", "tpr_mean", "fpr_mean", "f1_balanced_mean",
              "mcc_mean", "rec:gafgyt/tcp", "rec:gafgyt/udp"]].round(4).to_string(index=False))

    dev = df.groupby(["device", "config"]).macro_f1.mean().unstack()[CONFIGS]
    dev.to_csv(TAB / "ck1_per_device_macro_f1.csv")
    say("\nmacro-F1 theo thiết bị (TB 5 seed):\n" + dev[["V1int8", "V1int8+NR", "IF", "V4", "V4int8"]].round(4).to_string())

    rec_cols = sorted(c for c in df.columns if c.startswith("rec:"))
    rpa = df.groupby("config")[rec_cols].mean().loc[CONFIGS]
    rpa.columns = [c[4:] for c in rpa.columns]
    rpa.to_csv(TAB / "ck1_recall_per_attack.csv")
    tcpudp = df[df.config.isin(["V1int8", "V1int8+NR", "IF", "V4", "V4int8", "B0", "B0+NR"])] \
        .groupby(["device", "config"])[["rec:gafgyt/tcp", "rec:gafgyt/udp"]].mean().unstack()
    tcpudp.to_csv(TAB / "ck1_recall_tcp_udp_by_device.csv")

    # độ trễ phát hiện kiểu luồng (gói), trung vị qua thiết bị × seed
    dcols = sorted(c for c in df.columns if c.startswith("delay:"))
    dly = df.groupby("config")[dcols].median().loc[["V1int8", "V1int8+NR", "IF", "V4int8"]]
    dly.columns = [c[6:] for c in dly.columns]
    dly.to_csv(TAB / "ck1_stream_delay_median.csv")
    say("\nĐộ trễ phát hiện (gói, trung vị):\n" + dly.round(1).to_string())

    fresh.to_csv(TAB / "ck1_fresh_rate_by_device.csv", index=False)

    # tái lập V1 so với giữa kỳ (cùng lưới đánh giá)
    rep = []
    for _, r in df[df.config == "V1@midterm_grid"].iterrows():
        f = RAW / "E4_light" / r.device / f"seed={r.seed}" / "metrics.json"
        if f.exists():
            w = json.loads(f.read_text(encoding="utf-8"))["result"]["window"]
            rep.append({"device": r.device, "seed": r.seed, "ck_macro_f1": r.macro_f1, "gk_macro_f1": w["macro_f1"],
                        "abs_diff": abs(r.macro_f1 - w["macro_f1"])})
    rep = pd.DataFrame(rep)
    rep.to_csv(TAB / "ck1_reproduce_midterm_V1.csv", index=False)
    if len(rep):
        say(f"\nTái lập V1 giữa kỳ: {len(rep)} lần chạy, |Δmacro-F1| lớn nhất = {rep.abs_diff.max():.2e}, "
            f"trùng tuyệt đối (<1e-9): {(rep.abs_diff < 1e-9).sum()}/{len(rep)}")

    # kiểm định trên trung bình theo thiết bị
    dm = {c: df[df.config == c].groupby("device").macro_f1.mean() for c in CONFIGS}
    fm = {c: df[df.config == c].groupby("device").fpr.mean() for c in CONFIGS}
    tests = [("CK-RQ2: V3 > V1 int8", "V1int8+NR", "V1int8", "greater"),
             ("CK-RQ2: V3 > V1 fp32", "V1int8+NR", "V1", "greater"),
             ("V3 vs IF", "V1int8+NR", "IF", "two-sided"),
             ("B0+NR > B0", "B0+NR", "B0", "greater"),
             ("IF+NR > IF", "IF+NR", "IF", "greater"),
             ("CK-RQ4: V4 > V1", "V4", "V1", "greater"),
             ("V4 int8 > V1 int8", "V4int8", "V1int8", "greater"),
             ("V4 int8 vs V3", "V4int8", "V1int8+NR", "two-sided"),
             ("V4 vs IF", "V4", "IF", "two-sided")]
    tr = []
    for name, a, b, alt in tests:
        tr.append({"test": name, "metric": "macro_f1", "a": a, "b": b, "alternative": alt, **wilcoxon(dm[a], dm[b], alt)})
    tr.append({"test": "FPR: V3 vs V1 int8", "metric": "fpr", "a": "V1int8+NR", "b": "V1int8", "alternative": "two-sided",
               **wilcoxon(fm["V1int8+NR"], fm["V1int8"], "two-sided")})
    t = pd.DataFrame(tr)
    t["p_holm"] = holm(t.p.tolist())
    t.to_csv(TAB / "ck1_stat_tests.csv", index=False)
    say("\n" + t[["test", "n", "mean_diff", "wins", "ties", "p", "p_holm"]].round(4).to_string(index=False))

    # ablation cửa sổ NR
    ab = abl.groupby(["mode", "n"])[["k", "tpr", "fpr", "macro_f1", "f1_balanced", "detect_delay_samples_mean",
                                     "recall_tcp", "recall_udp", "opt_fpr"]].mean().reset_index()
    ab.to_csv(TAB / "ck1_ablation_nr_window.csv", index=False)
    say("\nAblation cửa sổ NR (V1 int8 + NR):\n" + ab.round(4).to_string(index=False))

    # tiêu chí CK-RQ1, RQ2, RQ4 (RQ3 cần benchmark – xem 15_ck1_bench.py)
    v3 = df[df.config == "V1int8+NR"]
    rec_dev = v3.groupby("device")[["rec:gafgyt/tcp", "rec:gafgyt/udp"]].mean()
    ok_dev = int(((rec_dev >= 0.95).all(axis=1)).sum())
    fpr_v3 = summ.set_index("config").loc["V1int8+NR", "fpr_mean"]
    f1 = summ.set_index("config").macro_f1_mean
    p2 = t.set_index("test").loc["CK-RQ2: V3 > V1 int8", "p"]
    p2b = t.set_index("test").loc["CK-RQ2: V3 > V1 fp32", "p"]
    p4 = t.set_index("test").loc["CK-RQ4: V4 > V1", "p"]
    params_v4 = df[df.config == "V4"].params.median()
    crit = [
        {"RQ": "CK-RQ1", "criterion": "recall tcp & udp ≥ 0.95 ở ≥ 8/9 thiết bị, FPR TB ≤ 0.005 (V3)",
         "value": f"{ok_dev}/9 thiết bị, FPR={fpr_v3:.4f}", "pass": bool(ok_dev >= 8 and fpr_v3 <= 0.005)},
        {"RQ": "CK-RQ2", "criterion": "macro-F1 V3 > V1 (Wilcoxon p<0.05) và V3 ≥ 0.886",
         "value": f"V3={f1['V1int8+NR']:.4f}, p(vs V1 int8)={p2:.4f}, p(vs V1 fp32)={p2b:.4f}",
         "pass": bool(p2 < 0.05 and p2b < 0.05 and f1["V1int8+NR"] >= 0.886)},
        {"RQ": "CK-RQ4", "criterion": "V4 tham số ≤ 8059 và macro-F1 V4 > V1 (p<0.05)",
         "value": f"tham số {params_v4:.0f} (trung vị; {df[df.config == 'V4'].params.min():.0f}–{df[df.config == 'V4'].params.max():.0f} theo thiết bị), V4={f1['V4']:.4f} vs V1={f1['V1']:.4f}, p={p4:.4f}",
         "pass": bool(params_v4 <= 8059 and p4 < 0.05)},
    ]
    pd.DataFrame(crit).to_csv(TAB / "ck1_criteria_partial.csv", index=False)
    say("\n" + pd.DataFrame(crit).to_string(index=False))

    figures(df, summ, rpa, ab, fresh)
    (ROOT / "results" / "ck1_aggregate.log").write_text("\n".join(LOG), encoding="utf-8")


def figures(df, summ, rpa, ab, fresh) -> None:
    # 1) recall theo loại tấn công
    sel = ["V1int8", "V1int8+NR", "V4int8", "IF"]
    cols = {"V1int8": "#d62728", "V1int8+NR": "#2ca02c", "V4int8": "#9467bd", "IF": "#7f7f7f"}
    atts = list(rpa.columns)
    fig, ax = plt.subplots(figsize=(10, 3.4))
    w = 0.2
    for i, c in enumerate(sel):
        ax.bar(np.arange(len(atts)) + (i - 1.5) * w, rpa.loc[c, atts], w, label=LABEL[c], color=cols[c])
    ax.set_xticks(np.arange(len(atts)))
    ax.set_xticklabels(atts, rotation=20, fontsize=8)
    ax.set_ylabel("Recall cửa sổ (TB 9 thiết bị × 5 seed)")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=8, ncol=4, loc="lower left")
    ax.set_title("CK1: recall theo loại tấn công – NR lấp lỗ hổng gafgyt tcp/udp")
    fig.tight_layout()
    fig.savefig(FIG / "fig_ck1_recall_per_attack.png", dpi=140)
    plt.close(fig)

    # 2) macro-F1 theo thiết bị
    dev = df.groupby(["device", "config"]).macro_f1.mean().unstack()
    names = {"Provision_PT_737E": "PT-737E", "Provision_PT_838": "PT-838", "SimpleHome_XCS7_1002": "SH-1002",
             "SimpleHome_XCS7_1003": "SH-1003"}
    short = [next((v for k, v in names.items() if d.startswith(k)), d.split("_")[0]) for d in dev.index]
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for i, c in enumerate(sel):
        ax.bar(np.arange(len(dev)) + (i - 1.5) * w, dev[c], w, label=LABEL[c], color=cols[c])
    ax.set_xticks(np.arange(len(dev)))
    ax.set_xticklabels(short, fontsize=9)
    ax.set_ylabel("macro-F1 cửa sổ (TB 5 seed)")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=8, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "fig_ck1_macro_f1_by_device.png", dpi=140)
    plt.close(fig)

    # 3) tỉ lệ gói nguồn mới theo loại lưu lượng (seed 42)
    fr = fresh.set_index("device")
    segs = ["fresh:train", "fresh:opt", "fresh:benign", "fresh:gafgyt/scan", "fresh:mirai/scan", "fresh:mirai/syn",
            "fresh:gafgyt/tcp", "fresh:gafgyt/udp"]
    segs = [s for s in segs if s in fr.columns]
    m = fr[segs].mean()
    fig, ax = plt.subplots(figsize=(7.5, 3.0))
    ax.bar(range(len(segs)), m.to_numpy() * 100, color=["#1f77b4"] * 3 + ["#ff7f0e"] * (len(segs) - 3))
    for i, v in enumerate(m.to_numpy() * 100):
        ax.text(i, v + 1, f"{v:.2f}%", ha="center", fontsize=7)
    ax.set_xticks(range(len(segs)))
    ax.set_xticklabels([s[6:] for s in segs], rotation=15, fontsize=8)
    ax.set_ylabel("% gói có H_L0.01_weight < 1.5")
    ax.set_title("Tỉ lệ gói 'nguồn mới' (TB 9 thiết bị)")
    ax.set_ylim(0, 110)
    fig.tight_layout()
    fig.savefig(FIG / "fig_ck1_fresh_rate.png", dpi=140)
    plt.close(fig)

    # 4) ablation n
    a = ab[ab["mode"] == "or"]
    fig, ax1 = plt.subplots(figsize=(5.5, 3.2))
    ax1.plot(a.n, a.macro_f1, "o-", label="macro-F1 (V1 int8 + NR)")
    ax1.set_xscale("log")
    ax1.set_xticks(a.n, [str(int(n)) for n in a.n])
    ax1.minorticks_off()
    ax1.set_xlabel("Cửa sổ NR n (gói)")
    ax1.set_ylabel("macro-F1")
    ax2 = ax1.twinx()
    ax2.plot(a.n, a.fpr * 100, "s--", color="#d62728", label="FPR (%)")
    ax2.set_ylabel("FPR (%)")
    ax1.axvline(100, ls=":", color="k", lw=0.8)
    fig.legend(fontsize=8, loc="lower center", ncol=2)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(FIG / "fig_ck1_ablation_n.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
