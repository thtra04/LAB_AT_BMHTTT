"""Gom số liệu cuối kỳ cho slide (report/deck_ck.json). Chạy sau 14, 15, 16, 18, 19:  python report/export_deck_ck.py"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
T = ROOT / "results" / "tables"
SHORT = {"Danmini_Doorbell": "Danmini", "Ecobee_Thermostat": "Ecobee", "Ennio_Doorbell": "Ennio",
         "Philips_B120N10_Baby_Monitor": "Philips", "Provision_PT_737E_Security_Camera": "PT-737E",
         "Provision_PT_838_Security_Camera": "PT-838", "Samsung_SNH_1011_N_Webcam": "Samsung",
         "SimpleHome_XCS7_1002_WHT_Security_Camera": "SH-1002", "SimpleHome_XCS7_1003_WHT_Security_Camera": "SH-1003"}


def num(x):
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


SHORT_CRIT = {
    "CK-RQ1": "V3: recall tcp & udp ≥ 0,95 ở ≥ 8/9 thiết bị; FPR TB ≤ 0,005",
    "CK-RQ2": "macro-F1 V3 > V1 (p < 0,05) và ≥ 0,886 (IF giữa kỳ)",
    "CK-RQ3": "NR: p95 +≤ 1 µs, trạng thái ≤ 1 KB, gói V3 ≤ 50 KB",
    "CK-RQ4": "V4 ≤ 8.059 tham số và macro-F1 V4 > V1 (p < 0,05)",
    "CK-RQ5": "Lai V3: ASR −≥ 20% so với time-based cùng số MTD; lộ diện < lai V1",
    "CK-RQ6(a)": "FedAvg trong ±0,03 so với tập trung",
    "CK-RQ6(b)": "Gộp bền vững |Δ| ≤ 0,03, FedAvg giảm > 0,05",
}


def episode_phrase(r: dict) -> str:
    if r["success"]:
        return (f"kẻ tấn công chiếm được V8 ở bước {r['t_target']} dù đã có {r['moves']} lần MTD "
                f"({r['event_moves']} do cảnh báo)")
    return f"V8 được giữ suốt {r['steps']} bước với {r['moves']} lần MTD, {r['event_moves']} lần do cảnh báo"


def trace_text() -> dict:
    tr = json.loads((ROOT / "results" / "ck2_trace_example.json").read_text(encoding="utf-8"))
    return {k: episode_phrase(v) for k, v in tr.items()}


def demo_numbers() -> dict:
    """Chạy đúng các bước demo qua TestClient (CSDL tạm) để kịch bản ghi đúng con số sẽ thấy trên màn hình."""
    import os
    import tempfile

    os.environ["DT043_DB"] = str(Path(tempfile.mkdtemp()) / "deck.sqlite3")
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
    sys.path.insert(0, str(ROOT))
    from fastapi.testclient import TestClient

    from backend.app import main as be

    out = {}
    with TestClient(be.app) as c:
        for seg in ("gafgyt/tcp", "benign"):
            out["tcp" if seg != "benign" else "benign"] = c.post("/api/replay/Ennio_Doorbell",
                                                                params={"segment": seg, "n": 2000}).json()
        for det in ("V1", "V3"):
            e = c.get("/api/emulation", params={"policy": f"hybrid_{det}", "attacker": "evasive", "seed": 7}).json()
            out[f"emu_{det}"] = episode_phrase(e["summary"])
    return out


def conclusion(D: dict) -> dict:
    K = D["ck1"]["configs"]
    v1, v3 = K["V1int8"], K["V1int8+NR"]
    n_ok = sum(bool(r["pass"]) for r in D["crit"])
    pol = {(r["attacker"], r["policy"]): r for r in D["ck2"]["policies"]}
    e1, e3 = pol.get(("evasive", "hybrid V1 T=60"), {}), pol.get(("evasive", "hybrid V3 T=60"), {})
    cen = D["ck3"]["central"]
    done = [f"Tìm ra nguyên nhân gốc của lỗi tcp/udp và sửa bằng NR: macro-F1 {v1['macro_f1']:.3f} → {v3['macro_f1']:.3f}, "
            f"recall tcp/udp → {v3['rec_tcp']:.2f}, gần như không tốn tài nguyên edge.",
            f"MTD lai vòng kín trên topology bài báo chính: với kẻ tấn công né tránh, ASR {e1.get('asr', 0):.2f} (V1) → "
            f"{e3.get('asr', 0):.2f} (V3).",
            f"Học liên kết 9 gateway: FedAvg {cen['fedavg_none_macro_f1_9']:.3f} so với tập trung "
            f"{cen['centralized_macro_f1_9']:.3f}; median/trimmed-mean giữ model lành khi một client khuếch đại cập nhật, "
            "còn FedAvg bị phá hủy mà macro-F1 không phản ánh.",
            f"Hệ thống 4 tầng nâng cấp, {D.get('n_tests', 0)} test; đạt {n_ok}/{len(D['crit'])} mục tiêu chí chốt trước."]
    limits = ["Chưa có Raspberry Pi thật → đo trên ARM, đo cả pipeline trích đặc trưng AfterImage.",
              f"FPR của NR ({v3['fpr']:.4f}) do trôi benign → chọn k* trên nhiều đoạn benign / cập nhật k* trực tuyến.",
              "NR cần kẻ tấn công giả mạo nguồn → thêm tín hiệu tốc độ khác (số cổng, kích thước gói).",
              "Mạng giả lập dùng hằng số giả định → chạy trên testbed ảo hóa (Mininet/VM) với gói tin thật.",
              "FL chưa có differential privacy, mã hóa; dữ liệu non-IID làm FedAvg kém một số thiết bị; máy chủ FL cần "
              "giám sát val loss/độ lớn cập nhật vì macro-F1 phía client che được model hỏng."]
    say = (f"Tóm lại: một bộ đếm 100 byte lấp được lỗ hổng lớn nhất của bài giữa kỳ, đổi lại báo động giả tăng; bộ phát hiện "
           f"tốt hơn làm MTD lai vòng kín hiệu quả hơn với kẻ tấn công né tránh; và học liên kết làm được nhưng còn khoảng "
           f"cách so với huấn luyện tập trung.")
    return {"done": done, "limits": limits, "say": say}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    D: dict = {}
    g = pd.read_csv(T / "summary_by_config.csv").set_index("exp")
    q = pd.read_csv(T / "quantization_summary.csv")
    q = q[(q.exp == "E4_light") & (q["mode"] == "int8") & (q.calib == "recal")].iloc[0]
    D["gk"] = {k: {m: num(g.loc[e, f"{m}_mean"]) for m in ("macro_f1", "tpr", "fpr")} for k, e in
               (("b0", "E1_baseline"), ("b1", "E2_shared_pdnorm"), ("iforest", "E3_iforest"))}
    D["gk"]["v1q"] = {m: num(q[f"{m}_mean"]) for m in ("macro_f1", "tpr", "fpr")}

    # ---------------------------------------------------------------- CK1
    c1 = pd.read_csv(T / "ck1_summary_by_config.csv").set_index("config")
    D["ck1"] = {"configs": {k: {"label": r.label, "macro_f1": num(r.macro_f1_mean), "ci": num(r.macro_f1_ci95),
                                "tpr": num(r.tpr_mean), "fpr": num(r.fpr_mean), "mcc": num(r.mcc_mean),
                                "rec_tcp": num(r["rec:gafgyt/tcp"]), "rec_udp": num(r["rec:gafgyt/udp"]),
                                "params": num(r.params), "size_kb": num(r.size_bytes / 1024)} for k, r in c1.iterrows()}}
    fr = pd.read_csv(T / "ck1_fresh_rate_by_device.csv").set_index("device")
    others = [c for c in fr.columns if c.startswith("fresh:") and c[6:] not in ("train", "opt", "benign", "gafgyt/tcp",
                                                                                "gafgyt/udp")]
    D["ck1"]["fresh"] = {"benign_min": num(fr["fresh:benign"].min()), "benign_max": num(fr["fresh:benign"].max()),
                         "tcp": num(fr["fresh:gafgyt/tcp"].mean()), "udp": num(fr["fresh:gafgyt/udp"].mean()),
                         "others_max": num(fr[others].max().max()), "k": {SHORT[d]: int(v) for d, v in fr.k.items()}}
    tests = pd.read_csv(T / "ck1_stat_tests.csv").set_index("test")
    D["ck1"]["tests"] = {k: {"p": num(r.p), "p_holm": num(r.p_holm), "wins": num(r.wins), "diff": num(r.mean_diff)}
                         for k, r in tests.iterrows()}
    runs = pd.read_csv(T / "ck1_runs_long.csv")
    per = runs[runs.config.isin(["V1int8", "V1int8+NR", "NR"])].groupby(["device", "config"])[
        ["fpr", "rec:gafgyt/tcp", "rec:gafgyt/udp", "macro_f1"]].mean().unstack()
    D["ck1"]["devices"] = [{"dev": SHORT[d], "fpr_v1": num(per.loc[d, ("fpr", "V1int8")]),
                            "fpr_nr": num(per.loc[d, ("fpr", "NR")]), "fpr_v3": num(per.loc[d, ("fpr", "V1int8+NR")]),
                            "tcp_v1": num(per.loc[d, ("rec:gafgyt/tcp", "V1int8")]),
                            "tcp_v3": num(per.loc[d, ("rec:gafgyt/tcp", "V1int8+NR")]),
                            "udp_v3": num(per.loc[d, ("rec:gafgyt/udp", "V1int8+NR")]),
                            "f1_v3": num(per.loc[d, ("macro_f1", "V1int8+NR")])} for d in per.index]
    dl = pd.read_csv(T / "ck1_stream_delay_median.csv").set_index("config")
    D["ck1"]["delay"] = {k: {a: num(v) for a, v in r.items()} for k, r in dl.iterrows()}
    ab = pd.read_csv(T / "ck1_ablation_nr_window.csv")
    D["ck1"]["ablation"] = [{k: num(v) for k, v in r.items()} for _, r in ab[ab["mode"] == "or"].iterrows()]
    b = pd.read_csv(ROOT / "results" / "raw" / "CK1_edge" / "bench.csv").groupby("loop")[
        ["p50_us", "p95_us", "throughput_samples_s", "energy_proxy_uJ", "size_bytes", "nr_state_bytes"]].mean()
    D["ck1"]["bench"] = {k: {m: num(v) for m, v in r.items()} for k, r in b.iterrows()}

    # ---------------------------------------------------------------- CK2
    c2 = pd.read_csv(T / "ck2_policies.csv")
    D["ck2"] = {"policies": [{k: num(v) for k, v in r.items()} for _, r in c2.iterrows()]}
    s2 = pd.read_csv(T / "ck2_vs_time_same_budget.csv")
    D["ck2"]["same"] = [{k: num(v) for k, v in r.items()} for _, r in s2.iterrows()]
    D["ck2"]["config"] = pd.read_csv(T / "ck2_detector_config.csv").to_dict("records")

    # ---------------------------------------------------------------- CK3
    c3 = pd.read_csv(T / "ck3_summary.csv")
    D["ck3"] = {"summary": [{k: num(v) for k, v in r.items()} for _, r in c3.iterrows()],
                "delta": [{k: num(v) for k, v in r.items()} for _, r in pd.read_csv(T / "ck3_attack_delta.csv").iterrows()],
                "central": {k: num(v) for k, v in pd.read_csv(T / "ck3_vs_centralized.csv").iloc[0].items()}}
    cr = pd.read_csv(T / "ck_criteria_check.csv")
    D["crit"] = [{k: num(v) for k, v in r.items()} for _, r in cr.iterrows()]
    for r in D["crit"]:
        r["short"] = SHORT_CRIT.get(r["RQ"], r["criterion"])
        r["value_short"] = r["value"] if len(r["value"]) < 330 else r["value"][:327] + "…"
    log = ROOT / "results" / "pytest_ck.log"
    import re
    m = re.search(r"(\d+) passed", log.read_text(encoding="utf-8", errors="replace")) if log.exists() else None
    D["n_tests"] = int(m.group(1)) if m else 0
    D["trace"] = trace_text()
    demo = demo_numbers()
    D["concl"] = conclusion(D)
    from narration_ck import build
    D.update(build(D, demo))
    out = HERE / "deck_ck.json"
    out.write_text(json.dumps(D, ensure_ascii=False, indent=1, default=num), encoding="utf-8")
    print("đã ghi", out)


if __name__ == "__main__":
    main()
