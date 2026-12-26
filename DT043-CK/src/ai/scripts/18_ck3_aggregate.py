"""CK3 – tổng hợp thí nghiệm học liên kết (FL): bảng, so sánh với model chung huấn luyện tập trung (giữa kỳ,
E2_shared_pdnorm – cùng kiến trúc Meidan, chuẩn hóa theo thiết bị), đánh giá CK-RQ6, hình.

Quy ước (ghi trong báo cáo):
  * macro-F1 "trung thực" = trung bình 8 client không độc hại (bỏ Provision_PT_737E – client được chỉ định độc hại),
    tính cho MỌI kịch bản kể cả "none" để các so sánh cùng tập thiết bị.
  * CK-RQ6(a): FedAvg không tấn công, trung bình 9 thiết bị, so với E2_shared_pdnorm (trung bình 9 thiết bị), cùng 5 seed.
  * CK-RQ6(b): xét từng kịch bản tấn công (data, boost); đạt khi ở CẢ HAI kịch bản: FedAvg giảm > 0.05 so với FedAvg
    không tấn công VÀ có ít nhất một cách gộp bền vững (median/trimmed) giữ |Δ| ≤ 0.03 so với chính nó khi không tấn công.

Chạy:  python ai/scripts/18_ck3_aggregate.py
Đầu ra: results/tables/ck3_*.csv, results/figures/fig_ck3_*.png, results/ck3_aggregate.log
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW, TAB, FIG = ROOT / "results" / "raw" / "CK3", ROOT / "results" / "tables", ROOT / "results" / "figures"
AGGS, ATTACKS = ("fedavg", "median", "trimmed"), ("none", "data", "boost")
AGG_LABEL = {"fedavg": "FedAvg", "median": "Median", "trimmed": "Trimmed-mean"}
ATT_LABEL = {"none": "không tấn công", "data": "đầu độc dữ liệu", "boost": "khuếch đại cập nhật ×9"}
LOG: list[str] = []


def say(*a) -> None:
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def ci95(x) -> float:
    x = np.asarray(x, dtype=float)
    return float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan")


def load(raw: Path = RAW) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rows, hist, runs = [], [], []
    for f in sorted(raw.glob("*_*/seed=*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        mal = r.get("malicious_designated")
        for d, v in r["per_device"].items():
            w = v["window"]
            rows.append({"aggregator": r["aggregator"], "attack": r["attack"], "seed": r["seed"], "device": d,
                         "designated_malicious": d == mal, "macro_f1": w["macro_f1"], "tpr": w["tpr"], "fpr": w["fpr"],
                         "f1_balanced": w.get("f1_balanced"), "mcc": w.get("mcc"), "roc_auc": v.get("roc_auc"),
                         "thr": v["thr"], "ws": v["ws"], **{f"rec:{k}": x for k, x in
                                                          (w.get("recall_per_attack") or {}).items()}})
        for h in r["history"]:
            hist.append({"aggregator": r["aggregator"], "attack": r["attack"], "seed": r["seed"], **h})
        runs.append({"aggregator": r["aggregator"], "attack": r["attack"], "seed": r["seed"],
                     "rounds_run": r["rounds_run"], "best_round": r["best_round"], "best_val": r["best_val"],
                     "params": r["params"], "bytes_per_model": r["bytes_per_model"],
                     "comm_mb": r["comm_bytes_total"] / 1e6, "wall_s": r["wall_s"],
                     "round_time_s": float(np.mean([h["round_time_s"] for h in r["history"]]))})
    return pd.DataFrame(rows), pd.DataFrame(hist), pd.DataFrame(runs)


def centralized_reference() -> pd.DataFrame:
    """Model chung huấn luyện tập trung của giữa kỳ (B1 chung + pdnorm), macro-F1 theo thiết bị × seed."""
    rl = pd.read_csv(TAB / "runs_long.csv")
    return rl[rl.exp == "E2_shared_pdnorm"][["device", "seed", "macro_f1", "tpr", "fpr"]]


def main() -> None:
    TAB.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    df, hist, runs = load()
    if df.empty:
        raise SystemExit("Chưa có kết quả CK3 (chạy ai/scripts/17_ck3_fl.py trước)")
    df.to_csv(TAB / "ck3_runs_long.csv", index=False)
    runs.to_csv(TAB / "ck3_runs_meta.csv", index=False)
    mal = df[df.designated_malicious].device.iloc[0]
    say(f"CK3: {len(runs)} lần chạy FL, {df.device.nunique()} client, client chỉ định độc hại: {mal}")

    honest = df[~df.designated_malicious]
    per_seed_h = honest.groupby(["aggregator", "attack", "seed"])[["macro_f1", "tpr", "fpr"]].mean()
    per_seed_all = df.groupby(["aggregator", "attack", "seed"])[["macro_f1", "tpr", "fpr"]].mean()
    out = []
    for (g, k), sub in per_seed_h.groupby(level=[0, 1]):
        m = runs[(runs.aggregator == g) & (runs.attack == k)]
        a9 = per_seed_all.loc[(g, k)]
        malrow = df[(df.aggregator == g) & (df.attack == k) & df.designated_malicious]
        out.append({"aggregator": g, "attack": k, "n_seeds": len(sub),
                    "honest_macro_f1_mean": sub.macro_f1.mean(), "honest_macro_f1_std": sub.macro_f1.std(ddof=1),
                    "honest_macro_f1_ci95": ci95(sub.macro_f1), "honest_tpr_mean": sub.tpr.mean(),
                    "honest_fpr_mean": sub.fpr.mean(), "all9_macro_f1_mean": a9.macro_f1.mean(),
                    "malicious_client_macro_f1": malrow.macro_f1.mean(),
                    "rounds_mean": m.rounds_run.mean(), "best_round_mean": m.best_round.mean(),
                    "best_val_median": m.best_val.median(),
                    "comm_mb_mean": m.comm_mb.mean(), "bytes_per_model": m.bytes_per_model.iloc[0],
                    "round_time_s_mean": m.round_time_s.mean(), "wall_s_mean": m.wall_s.mean()})
    summ = pd.DataFrame(out)
    summ["order"] = summ.aggregator.map(AGGS.index) * 10 + summ.attack.map(ATTACKS.index)
    summ = summ.sort_values("order").drop(columns="order")
    summ.to_csv(TAB / "ck3_summary.csv", index=False)
    say(summ.drop(columns=["bytes_per_model", "wall_s_mean"]).round(4).to_string(index=False))

    # Δ so với chính cách gộp đó khi không tấn công (ghép theo seed)
    deltas = []
    for g in AGGS:
        for k in ATTACKS[1:]:
            try:
                a = per_seed_h.loc[(g, k)].macro_f1
                b = per_seed_h.loc[(g, "none")].macro_f1
            except KeyError:
                continue
            j = a.index.intersection(b.index)
            d = a[j] - b[j]
            deltas.append({"aggregator": g, "attack": k, "n_seeds": len(j), "delta_mean": d.mean(),
                           "delta_ci95": ci95(d), "delta_min": d.min(), "delta_max": d.max()})
    dd = pd.DataFrame(deltas)
    dd.to_csv(TAB / "ck3_attack_delta.csv", index=False)
    say("\nΔ macro-F1 (8 client trung thực) so với cùng cách gộp khi không tấn công:\n" + dd.round(4).to_string(index=False))

    # so với tập trung (CK-RQ6a)
    ref = centralized_reference()
    ref_seed = ref.groupby("seed").macro_f1.mean()
    ref_seed_h = ref[ref.device != mal].groupby("seed").macro_f1.mean()
    fa = per_seed_all.loc[("fedavg", "none")].macro_f1 if ("fedavg", "none") in per_seed_all.index else pd.Series(dtype=float)
    j = fa.index.intersection(ref_seed.index)
    cen = {"centralized_macro_f1_9": ref_seed.mean(), "centralized_macro_f1_8honest": ref_seed_h.mean(),
           "fedavg_none_macro_f1_9": fa[j].mean() if len(j) else np.nan,
           "delta_fedavg_minus_central": (fa[j] - ref_seed[j]).mean() if len(j) else np.nan,
           "delta_ci95": ci95(fa[j] - ref_seed[j]) if len(j) > 1 else np.nan, "n_seeds": len(j)}
    pd.DataFrame([cen]).to_csv(TAB / "ck3_vs_centralized.csv", index=False)
    say("\nSo với tập trung (E2_shared_pdnorm):", json.dumps({k: round(float(v), 4) for k, v in cen.items()}))

    per_dev = df[(df.attack == "none")].groupby(["device", "aggregator"]).macro_f1.mean().unstack()
    per_dev["centralized"] = ref.groupby("device").macro_f1.mean()
    per_dev.to_csv(TAB / "ck3_per_device_none.csv")
    say("\nmacro-F1 theo thiết bị (không tấn công, TB seed):\n" + per_dev.round(4).to_string())

    # CK-RQ6
    a_ok = abs(cen["delta_fedavg_minus_central"]) <= 0.03
    b_detail, b_ok = [], True
    for k in ATTACKS[1:]:
        dk = dd[dd.attack == k].set_index("aggregator")
        if dk.empty or "fedavg" not in dk.index:
            b_ok = False
            continue
        fed_drop = -dk.loc["fedavg", "delta_mean"]
        robust = {g: float(dk.loc[g, "delta_mean"]) for g in ("median", "trimmed") if g in dk.index}
        robust_ok = any(abs(v) <= 0.03 for v in robust.values())
        ok = fed_drop > 0.05 and robust_ok
        b_ok &= ok
        b_detail.append(f"{k}: FedAvg Δ {-fed_drop:+.4f}; " + ", ".join(f"{g} Δ {v:+.4f}" for g, v in robust.items())
                        + (" → đạt" if ok else " → không đạt"))
    crit = pd.DataFrame([
        {"criterion": "CK-RQ6(a)", "target": "|macro-F1 FedAvg − tập trung| ≤ 0.03",
         "observed": f"FedAvg {cen['fedavg_none_macro_f1_9']:.4f} vs tập trung {cen['centralized_macro_f1_9']:.4f} "
                     f"(Δ {cen['delta_fedavg_minus_central']:+.4f})", "pass": bool(a_ok)},
        {"criterion": "CK-RQ6(b)", "target": "gộp bền vững |Δ| ≤ 0.03 và FedAvg giảm > 0.05 (cả 2 kịch bản)",
         "observed": "; ".join(b_detail), "pass": bool(b_ok)}])
    crit.to_csv(TAB / "ck3_criteria.csv", index=False)
    say("\n" + crit.to_string(index=False))

    # hình 1: macro-F1 trung thực theo cách gộp × kịch bản
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    w = 0.26
    colors = {"none": "#4c72b0", "data": "#dd8452", "boost": "#c44e52"}
    for i, k in enumerate(ATTACKS):
        s = summ[summ.attack == k].set_index("aggregator").reindex(AGGS)
        x = np.arange(len(AGGS)) + (i - 1) * w
        ax.bar(x, s.honest_macro_f1_mean, w, yerr=s.honest_macro_f1_ci95, capsize=3, color=colors[k],
               label=ATT_LABEL[k])
        for j, (xi, v) in enumerate(zip(x, s.honest_macro_f1_mean)):
            if np.isfinite(v):
                ax.text(xi + w * 0.08, v + 0.01, f"{v:.3f}", ha="left", fontsize=7)
            key = (AGGS[j], k)
            if key in per_seed_h.index.droplevel(2):
                pts = per_seed_h.loc[key].macro_f1.to_numpy()
                ax.scatter(np.full(len(pts), xi) + np.linspace(-w * 0.25, w * 0.25, len(pts)), pts, s=9,
                           color="k", zorder=3, label="từng seed" if (i, j) == (0, 0) else None)
    ax.axhline(cen["centralized_macro_f1_8honest"], ls="--", color="k", lw=0.9, label="tập trung (giữa kỳ B1)")
    ax.set_xticks(np.arange(len(AGGS)), [AGG_LABEL[g] for g in AGGS])
    ax.set_ylabel("macro-F1 (8 client trung thực)")
    lo = min(np.nanmin(summ.honest_macro_f1_mean), float(per_seed_h.macro_f1.min())) - 0.05
    ax.set_ylim(max(0, lo), 1.0)
    ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG / "fig_ck3_fl_macro_f1.png", dpi=140)
    plt.close(fig)

    # hình 2: hội tụ (val loss của client trung thực), seed 42
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.0), sharey=True)
    for ax, g in zip(axes, AGGS):
        for k in ATTACKS:
            h = hist[(hist.aggregator == g) & (hist.attack == k) & (hist.seed == 42)]
            if len(h):
                ax.plot(h["round"], h.val_loss, color=colors[k], label=ATT_LABEL[k])
        ax.set_title(AGG_LABEL[g], fontsize=10)
        ax.set_xlabel("vòng")
        ax.set_yscale("log")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("val loss (client trung thực)")
    axes[-1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(FIG / "fig_ck3_fl_convergence.png", dpi=140)
    plt.close(fig)
    posthoc(df, runs, ref)
    (ROOT / "results" / "ck3_aggregate.log").write_text("\n".join(LOG), encoding="utf-8")


def posthoc(df: pd.DataFrame, runs: pd.DataFrame, ref: pd.DataFrame) -> None:
    """Hậu kiểm (post-hoc, KHÔNG thuộc tiêu chí chốt trước): FedAvg không tấn công chạy nhiều vòng hơn (results/raw/
    CK3_posthoc) để xem khoảng cách với tập trung có phải do chưa hội tụ trong 40 vòng không."""
    raw = RAW.parent / "CK3_posthoc"
    if not raw.exists():
        return
    pdf, _, pruns = load(raw)
    if pdf.empty:
        return
    mal = df[df.designated_malicious].device.iloc[0] if df.designated_malicious.any() else None
    ref_seed = ref.groupby("seed").macro_f1.mean()
    out = []
    for (g, k, s), sub in pdf.groupby(["aggregator", "attack", "seed"]):
        base = df[(df.aggregator == g) & (df.attack == k) & (df.seed == s)]
        pr = pruns[(pruns.aggregator == g) & (pruns.attack == k) & (pruns.seed == s)].iloc[0]
        br = runs[(runs.aggregator == g) & (runs.attack == k) & (runs.seed == s)]
        out.append({"aggregator": g, "attack": k, "seed": s, "rounds_run": pr.rounds_run, "best_round": pr.best_round,
                    "macro_f1_9": sub.macro_f1.mean(), "honest_macro_f1": sub[sub.device != mal].macro_f1.mean(),
                    "base40_rounds_run": br.rounds_run.iloc[0] if len(br) else np.nan,
                    "base40_macro_f1_9": base.macro_f1.mean() if len(base) else np.nan,
                    "base40_honest_macro_f1": base[base.device != mal].macro_f1.mean() if len(base) else np.nan,
                    "centralized_macro_f1_9": ref_seed.get(s, np.nan), "comm_mb": pr.comm_mb})
    ph = pd.DataFrame(out)
    ph["delta_vs_central"] = ph.macro_f1_9 - ph.centralized_macro_f1_9
    ph.to_csv(TAB / "ck3_posthoc_rounds.csv", index=False)
    per_dev = pdf.groupby("device").macro_f1.mean().rename("posthoc").to_frame()
    per_dev["base40"] = df[(df.aggregator == "fedavg") & (df.attack == "none") & df.seed.isin(ph.seed)].groupby(
        "device").macro_f1.mean()
    per_dev["centralized"] = ref[ref.seed.isin(ph.seed)].groupby("device").macro_f1.mean()   # cùng các seed hậu kiểm như 2 cột kia
    per_dev.to_csv(TAB / "ck3_posthoc_per_device.csv")
    say("\n[HẬU KIỂM – không thuộc tiêu chí chốt trước] FedAvg nhiều vòng hơn:\n" + ph.round(4).to_string(index=False))
    say(per_dev.round(4).to_string())


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    main()
