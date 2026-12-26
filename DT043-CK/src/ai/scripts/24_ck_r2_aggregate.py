"""Vòng 2 – tổng hợp và đối chiếu 7 mục tiêu chí (ngưỡng và cách tính GIỮ NGUYÊN như vòng 1: dùng lại hàm của 14 và 19,
công thức CK-RQ6 như 18). Kết quả vòng 1 được in cạnh để so sánh, không bị ghi đè.

  python ai/scripts/24_ck_r2_aggregate.py
Đầu ra: results/tables/ckr2_*.csv, results/tables/ck_criteria_check_r2.csv, results/figures/fig_ckr2_vong2.png,
results/ck_r2_aggregate.log
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW, TAB = ROOT / "results" / "raw", ROOT / "results" / "tables"
V1_TAB = ROOT / "results" / "v1_goc_n100_backup" / "tables"        # bảng gốc vòng 1 (n = 100), nếu có
HONEST_OUT = "Provision_PT_737E_Security_Camera"
LOG: list[str] = []


def module(name: str):
    spec = importlib.util.spec_from_file_location("s" + name[:2], ROOT / "ai" / "scripts" / name)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


A14, A19 = module("14_ck1_aggregate.py"), module("19_ck_criteria.py")


def say(*a) -> None:
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def round1(name: str) -> pd.DataFrame:
    return pd.read_csv((V1_TAB if (V1_TAB / name).exists() else TAB) / name)


def load_checked(files: list[Path], expect: int, what: str) -> list[dict]:
    runs = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    if len(runs) != expect:
        raise SystemExit(f"{what}: có {len(runs)}/{expect} lần chạy – chưa đủ")
    if len({r["code_hash"] for r in runs}) != 1:
        raise SystemExit(f"{what}: các lần chạy dùng khác phiên bản mã nguồn")
    say(f"{what}: {len(runs)} lần chạy, code_hash {runs[0]['code_hash']}")
    return runs


def ck1() -> list[dict]:
    runs = load_checked(sorted((RAW / "CK1r2").glob("*/seed=*/metrics.json")), 45, "CK1 vòng 2")
    df = pd.DataFrame([{"device": m["device"], "seed": m["seed"], "config": c, "ws": r.get("ws"), "k": m["nr"]["k"],
                        **{x: r[x] for x in A14.KEYS}, "params": m["models"].get(c, {}).get("params"),
                        **{f"rec:{a}": v for a, v in r["recall_per_attack"].items()}}
                       for m in runs for c, r in m["result"].items()])
    df.to_csv(TAB / "ckr2_runs_long.csv", index=False)

    # tái lập vòng 1: cùng V1, V1 int8, và V3 khi dùng lại k* cũ
    old = round1("ck1_runs_long.csv").set_index(["config", "device", "seed"])[["macro_f1", "fpr"]]
    rep = {}
    for new, prev in (("V1", "V1"), ("V1int8", "V1int8"), ("V3@k_vong1", "V1int8+NR")):
        a = df[df.config == new].set_index(["device", "seed"])[["macro_f1", "fpr"]]
        d = (a - old.loc[prev].reindex(a.index)).abs().max(axis=1)
        rep[new] = d
        say(f"  tái lập vòng 1 – {new}: trùng {(d < 1e-9).sum()}/{len(d)}, lệch lớn nhất {d.max():.1e}")
    pd.DataFrame(rep).to_csv(TAB / "ckr2_reproduce_round1.csv")

    rec = [c for c in df.columns if c.startswith("rec:")]
    s = df.groupby("config", sort=False)[A14.KEYS + rec].mean()
    s.insert(1, "macro_f1_ci95", df.groupby(["config", "seed"]).macro_f1.mean().groupby("config").apply(A14.ci95))
    s.insert(0, "params", df.groupby("config").params.median())
    s.to_csv(TAB / "ckr2_summary.csv")
    say(s[["params", "macro_f1", "macro_f1_ci95", "tpr", "fpr", "rec:gafgyt/tcp", "rec:gafgyt/udp"]].round(4).to_string())
    dev = df.groupby(["device", "config"]).macro_f1.mean().unstack()
    dev.to_csv(TAB / "ckr2_per_device_macro_f1.csv")
    say("\n" + dev[["V1", "V1int8", "V1int8+NR", "V4v2", "V4v2_rec", "V4v2_tail"]].round(4).to_string())

    tests = []
    for name, a, b in (("CK-RQ2: V3 > V1 int8", "V1int8+NR", "V1int8"), ("CK-RQ2: V3 > V1 fp32", "V1int8+NR", "V1"),
                       ("CK-RQ4: V4 v2 > V1", "V4v2", "V1")):
        tests.append({"test": name, **A14.wilcoxon(dev[a], dev[b], "greater")})
    t = pd.DataFrame(tests)
    t["p_holm"] = A14.holm(t.p.tolist())
    t.to_csv(TAB / "ckr2_stat_tests.csv", index=False)
    say("\n" + t.round(4).to_string(index=False))
    p = t.p.tolist()

    v3 = df[df.config == "V1int8+NR"]
    ok = int((v3.groupby("device")[["rec:gafgyt/tcp", "rec:gafgyt/udp"]].mean() >= 0.95).all(axis=1).sum())
    f1, fpr = s.macro_f1, s.fpr["V1int8+NR"]
    par = df[df.config == "V4v2"].params
    return [{"RQ": "CK-RQ1", "value": f"{ok}/9 thiết bị, FPR={fpr:.4f}", "pass": bool(ok >= 8 and fpr <= 0.005)},
            {"RQ": "CK-RQ2", "value": f"V3={f1['V1int8+NR']:.4f}, p(vs V1 int8)={p[0]:.4f}, p(vs V1 fp32)={p[1]:.4f}",
             "pass": bool(p[0] < 0.05 and p[1] < 0.05 and f1["V1int8+NR"] >= 0.886)},
            {"RQ": "CK-RQ4", "value": f"tham số {par.median():.0f} (gồm bảng phân vị; {par.min():.0f}–{par.max():.0f}), "
                                      f"V4 v2={f1['V4v2']:.4f} vs V1={f1['V1']:.4f}, p={p[2]:.4f}",
             "pass": bool(par.max() <= 8059 and p[2] < 0.05)}]


def ck3() -> list[dict]:
    runs = load_checked([f for f in sorted((RAW / "CK3r2").glob("*/seed=*.json")) if "central" not in f.parent.name], 45, "CK3 vòng 2")
    cen = load_checked(sorted((RAW / "CK3r2" / "central_none").glob("seed=*.json")), 5, "Mốc tập trung")
    df = pd.DataFrame([{"aggregator": r["aggregator"], "attack": r["attack"], "seed": r["seed"], "device": d,
                        "ae": v["window"]["macro_f1"], "v3": v["window_nr"]["macro_f1"], "v3_fpr": v["window_nr"]["fpr"],
                        "v3_tpr": v["window_nr"]["tpr"], "best_val": r.get("best_val"), "rounds": r.get("rounds_run")}
                       for r in runs + cen for d, v in r["per_device"].items()])
    df.to_csv(TAB / "ckr2_fl_runs_long.csv", index=False)
    old = pd.read_csv(TAB / "runs_long.csv").query("exp == 'E2_shared_pdnorm'").set_index(["device", "seed"]).macro_f1
    c = df[df.aggregator == "central"].set_index(["device", "seed"]).ae
    d = (c - old.reindex(c.index)).abs()
    say(f"  tái lập mốc tập trung giữa kỳ (AE): trùng {(d < 1e-9).sum()}/{len(d)}, lệch lớn nhất {d.max():.1e}")

    # (a) FedAvg vs tập trung, trung bình 9 thiết bị, ghép theo seed
    m9 = df.groupby(["aggregator", "attack", "seed"])[["ae", "v3"]].mean()
    da = m9.loc[("fedavg", "none")] - m9.loc[("central", "none")]
    fa, ce = m9.loc[("fedavg", "none")].mean(), m9.loc[("central", "none")].mean()
    out = [{"RQ": "CK-RQ6(a)", "value": f"hệ V3: FedAvg {fa.v3:.4f} vs tập trung {ce.v3:.4f} (Δ {da.v3.mean():+.4f}); "
                                        f"AE đơn lẻ: {fa.ae:.4f} vs {ce.ae:.4f} (Δ {da.ae.mean():+.4f})",
            "pass": bool(abs(da.v3.mean()) <= 0.03), "pass_ae": bool(abs(da.ae.mean()) <= 0.03)}]
    # (b) 8 client trung thực, so với chính cách gộp đó khi không tấn công
    h = df[(df.device != HONEST_OUT) & (df.aggregator != "central")]
    m8 = h.groupby(["aggregator", "attack", "seed"])[["ae", "v3", "v3_fpr", "best_val"]].mean()
    m8.groupby(["aggregator", "attack"]).mean().to_csv(TAB / "ckr2_fl_summary.csv")
    say("\n8 client trung thực (TB 5 seed):\n" + m8.groupby(["aggregator", "attack"]).mean().round(4).to_string())
    rows = []
    for g in ("fedavg", "median", "trimmed"):
        for k in ("data", "evade"):
            x = m8.loc[(g, k)] - m8.loc[(g, "none")]
            rows.append({"aggregator": g, "attack": k, "delta_v3": x.v3.mean(), "ci95_v3": A14.ci95(x.v3), "min_v3": x.v3.min(),
                         "max_v3": x.v3.max(), "delta_ae": x.ae.mean(), "ci95_ae": A14.ci95(x.ae)})
    dl = pd.DataFrame(rows)
    dl.to_csv(TAB / "ckr2_fl_attack_delta.csv", index=False)
    say("\nΔ macro-F1 so với không tấn công:\n" + dl.round(4).to_string(index=False))

    def rule(col: str) -> tuple[bool, str]:
        p = dl.pivot(index="attack", columns="aggregator", values=col)
        good = (p.fedavg < -0.05) & ((p["median"].abs() <= 0.03) | (p.trimmed.abs() <= 0.03))
        return bool(good.all()), "; ".join(f"{k}: FedAvg {r.fedavg:+.4f}, median {r['median']:+.4f}, trimmed {r.trimmed:+.4f} "
                                           f"{'✓' if good[k] else '✗'}" for k, r in p.iterrows())
    b, txt = rule("delta_v3")
    b_ae, txt_ae = rule("delta_ae")
    out.append({"RQ": "CK-RQ6(b)", "value": f"hệ V3 – {txt}", "pass": b, "pass_ae": b_ae})
    say("\nCK-RQ6(b) nếu chỉ tính AE đơn lẻ:", txt_ae)
    return out


def figure() -> None:
    """Hình 4.8 của báo cáo: (a) FPR của V3 theo thiết bị ở hai vòng; (b) Δ macro-F1 của hệ V3 khi có máy khách độc hại."""
    ink, soft, grid = "#191919", "#666666", "#e7e7e7"
    plt.rcParams.update({"font.size": 7.5, "text.color": ink, "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": ink,
                         "axes.edgecolor": "#c2c2c2"})
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.3, 3.1), gridspec_kw={"width_ratios": [1, 1.12]})
    runs = pd.read_csv(TAB / "ckr2_runs_long.csv")
    f = runs.pivot_table(index="device", columns="config", values="fpr")[["V3@k_vong1", "V1int8+NR"]]
    short = {"Provision_PT_737E": "PT-737E", "Provision_PT_838": "PT-838", "SimpleHome_XCS7_1002": "SH-1002", "SimpleHome_XCS7_1003": "SH-1003"}
    names = [next((v for k, v in short.items() if d.startswith(k)), d.split("_")[0]) for d in f.index]
    v1, v2 = (np.append(f[c], f[c].mean()) for c in f)
    y = np.append(np.arange(len(f)), len(f) + 0.5)
    a.hlines(y, v2, v1, color="#c2c2c2", lw=1.5, zorder=2)
    a.scatter(v1, y, s=62, color="#84b9f3", edgecolor="white", lw=1, zorder=3, label="vòng 1 (k* = 2–7)")   # to hơn: vẫn thấy khi hai chấm trùng nhau
    a.scatter(v2, y, s=26, color="#1757ac", zorder=4, label="vòng 2 (k = 50)")
    a.axvline(0.005, color=soft, lw=1.1, ls=(0, (5, 3)), zorder=1)
    a.text(0.0053, y[-1] + 0.85, "ngưỡng cho trung bình: 0.005", color=soft, fontsize=6.5, va="center")
    a.text(v1[-1] + 0.0008, y[-1], f"{v1[-1]:.4f}", va="center", fontsize=7)
    a.text(v2[-1], y[-1] - 0.6, f"{v2[-1]:.4f}", va="center", ha="center", fontsize=7)
    a.set_yticks(y, names + ["Trung bình"])
    a.set_ylim(y[-1] + 1.3, -0.7)
    a.set_xlim(-0.0008, 0.0172)
    a.set_xticks([0, 0.005, 0.010, 0.015])
    a.set_title("(a) FPR của V3 trên tập kiểm thử", fontsize=8, loc="left", pad=22)

    d = pd.read_csv(TAB / "ckr2_fl_attack_delta.csv").set_index(["attack", "aggregator"]).delta_v3
    how = ["fedavg", "median", "trimmed"]
    for k, dy, col, lab in (("data", -0.17, "#f47230", "S1: đầu độc dữ liệu"), ("evade", 0.17, "#00b894", "S2: thay mô hình để né")):
        x, yy = d[k][how].to_numpy(), np.arange(3) + dy
        b.hlines(yy, x, 0, color=col, lw=1.5, zorder=2)
        b.scatter(x, yy, s=34, color=col, edgecolor="white", lw=1, zorder=3, label=lab)
        for xi, yi in zip(x, yy):
            left = xi < -0.05
            b.text(xi - 0.012 if left else 0.012, yi, f"{xi:+.4f}".replace("-", "−"), va="center", ha="right" if left else "left", fontsize=7)
    b.axvline(0, color="#c2c2c2", lw=0.8, zorder=1)
    b.axvline(-0.05, color=soft, lw=1.1, ls=(0, (5, 3)), zorder=1)
    b.text(-0.058, 2.62, "FedAvg phải giảm quá 0.05", color=soft, fontsize=6.5, va="center", ha="right")
    b.set_yticks(range(3), ["FedAvg", "Median", "Trimmed-\nmean"])
    b.set_ylim(2.85, -0.5)
    b.set_xlim(-0.41, 0.075)
    b.set_xticks([-0.3, -0.2, -0.1, 0], ["−0.3", "−0.2", "−0.1", "0"])
    b.set_title("(b) Δ macro-F1 của V3 khi bị tấn công", fontsize=8, loc="left", pad=22)
    for ax in (a, b):
        ax.grid(axis="x", color=grid, lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.01), ncol=2, frameon=False, fontsize=7, handletextpad=0.1, columnspacing=1,
                  borderaxespad=0)
    fig.tight_layout(w_pad=1.5)
    fig.savefig(ROOT / "results" / "figures" / "fig_ckr2_vong2.png", dpi=300)
    plt.close(fig)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rows = ck1() + ck3()
    metas = [json.loads(f.read_text(encoding="utf-8")).get("exp") for f in (ROOT / "artifacts" / "deploy").glob("*/meta.json")]
    if set(metas) != {"CK1r2"}:
        raise SystemExit(f"artifacts/deploy chưa phải gói vòng 2: {set(metas)} (chạy 08_export_deploy.py --exp CK1r2)")
    rows += [A19.rq3("CK1r2_edge"), A19.rq5("ck2r2_")]
    new = pd.DataFrame(rows).set_index("RQ")
    old = round1("ck_criteria_check.csv").set_index("RQ")
    t = pd.DataFrame({"criterion": old.criterion, "vong1": old.value, "vong1_dat": old["pass"], "vong2": new.value, "vong2_dat": new["pass"],
                      "vong2_dat_neu_chi_AE": new.pass_ae})
    t.to_csv(TAB / "ck_criteria_check_r2.csv")
    figure()
    say("")
    for q, r in t.iterrows():
        say(f"{q}: vòng 1 {'ĐẠT' if r.vong1_dat else 'không đạt'} → vòng 2 {'ĐẠT' if r.vong2_dat else 'KHÔNG ĐẠT'} | {r.vong2}")
    say(f"\nVòng 1 (tiêu chí chốt trước): {int(t.vong1_dat.sum())}/7. Vòng 2 (thiết kế lại sau khi thấy vòng 1): {int(t.vong2_dat.sum())}/7")
    (ROOT / "results" / "ck_r2_aggregate.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
