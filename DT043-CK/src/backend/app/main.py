"""Backend FastAPI – DT043 (bản cuối kỳ: V3 = V1 int8 + NR, mô phỏng MTD vòng kín CK2, bảng CK1/CK3).

Chạy (từ thư mục DT043-CK/src):  .venv\\Scripts\\python -m uvicorn backend.app.main:app --port 8000
Mở dashboard:            http://127.0.0.1:8000/
Tài liệu API (Swagger):  http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import sys
from contextlib import asynccontextmanager

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import settings as S
from .detector import DetectorRegistry
from .mtd import HybridMTD
from .schemas import DetectRequest, DetectResponse, ReplayResponse

sys.path.insert(0, str(S.PROJECT))
sys.path.insert(0, str(S.PROJECT / "ai" / "src"))
from db.repository import Repository  # noqa: E402

STATE: dict = {}


def init_state(deploy_dir=S.DEPLOY_DIR, db_path=S.DB_PATH) -> None:
    repo = Repository(db_path)
    reg = DetectorRegistry(deploy_dir, S.TFLITE_THREADS)
    for name, det in reg.detectors.items():
        m = det.meta
        repo.register_model(name, m["variant"], m["quant_mode"], det.dim, m.get("params", 0), det.size_bytes,
                            det.threshold, det.window_size, det.sha256)
    STATE.update(repo=repo, registry=reg, mtd=HybridMTD(repo, S.MTD_TIME_PERIOD_S))


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if "repo" not in STATE:
        init_state()
    yield


app = FastAPI(title="DT043 – IoT botnet detection API", version="1.0", lifespan=lifespan)


def _severity(ratio: float) -> str:
    return "high" if ratio >= 0.5 else "medium" if ratio >= 0.1 else "low"


def _process(device: str, x: np.ndarray, source: str) -> tuple[dict, object]:
    try:
        det = STATE["registry"].get(device)
    except KeyError:
        raise HTTPException(404, f"Không có model cho thiết bị '{device}'") from None
    try:
        res = det.detect(x)
    except ValueError as e:
        raise HTTPException(422, str(e)) from None
    repo = STATE["repo"]
    dev_id = repo.device_id(device)
    model_id = repo.active_model_id(dev_id)
    n_alarm = int(res.window_alarms.sum())
    batch_id = repo.add_batch(dev_id, model_id, source, len(x), int(res.flags.sum()), n_alarm,
                              float(res.mse.max()), float(res.mse.mean()), res.infer_us_per_sample)
    alert_id, mtd_ids = None, []
    extra = {"variant": det.meta.get("variant")}
    reason = "AE"
    if res.nr_alarms is not None:
        n_ae, n_nr = int(res.ae_alarms.sum()), int(res.nr_alarms.sum())
        reason = "+".join(r for r, n in (("AE", n_ae), ("NR", n_nr)) if n) or "AE"
        extra.update(n_alarm_ae=n_ae, n_alarm_nr=n_nr, n_fresh=int(res.fresh.sum()), nr_n=det.nr["n"],
                     nr_k=det.nr["k"])
    if n_alarm > 0:
        ratio = n_alarm / max(len(res.window_alarms), 1)
        alert_id = repo.add_alert(dev_id, batch_id, _severity(ratio), res.first_alarm, ratio)
        mtd_ids = STATE["mtd"].on_alert(device, dev_id, alert_id, reason)
        extra["alarm_reason"] = reason
    summary = {"device": device, "batch_id": batch_id, "n_samples": len(x), "n_flagged": int(res.flags.sum()),
               "n_windows": int(len(res.window_alarms)), "n_alarm_windows": n_alarm,
               "threshold": det.threshold, "window_size": det.window_size,
               "infer_us_per_sample": res.infer_us_per_sample, "alert_id": alert_id, "mtd_action_ids": mtd_ids,
               **extra}
    return summary, res


def _block_any(a: np.ndarray, step: int) -> list[int]:
    """Giảm số điểm gửi FE: mỗi khối `step` phần tử → 1 nếu có ít nhất một cảnh báo (không làm mất cảnh báo)."""
    a = np.asarray(a, dtype=bool)
    if step <= 1:
        return a.astype(int).tolist()
    return np.logical_or.reduceat(a, np.arange(0, len(a), step)).astype(int).tolist()


# --------------------------------------------------------------------------- API
@app.get("/api/health")
def health():
    reg = STATE["registry"]
    return {"status": "ok", "models_loaded": len(reg.detectors), "bundle_errors": reg.errors}


@app.get("/api/devices")
def devices():
    return STATE["repo"].list_devices()


@app.post("/api/detect", response_model=DetectResponse)
def detect(req: DetectRequest):
    x = np.asarray(req.features, dtype=np.float64)
    if x.ndim != 2:
        raise HTTPException(422, "features phải là ma trận 2 chiều")
    summary, res = _process(req.device, x, "api")
    return {**summary, "mse": res.mse.tolist(), "flags": res.flags.tolist()}


@app.post("/api/replay/{device}", response_model=ReplayResponse)
def replay(device: str, segment: str = Query("benign", pattern=r"^(benign|gafgyt/\w+|mirai/\w+)$"),
           n: int = Query(2000, ge=10, le=S.MAX_SAMPLES_PER_REQUEST), offset: int = Query(0, ge=0)):
    """Phát lại dữ liệu N-BaIoT công khai (offline) qua bộ phát hiện. Benign chỉ lấy phần TEST (1/3 cuối)."""
    path = S.PROCESSED_DIR / device / (segment.replace("/", "__") + ".parquet")
    if not path.exists():
        raise HTTPException(404, f"Không có dữ liệu {device}/{segment}")
    try:
        cols = STATE["registry"].get(device).meta["feature_columns"]
    except KeyError:
        raise HTTPException(404, f"Không có model cho thiết bị '{device}'") from None
    df = pd.read_parquet(path, columns=cols)
    if segment == "benign":
        df = df.iloc[int(round(len(df) * 2 / 3)) + 500:]
    if offset >= len(df):
        raise HTTPException(422, f"offset vượt quá {len(df)} dòng")
    x = df.iloc[offset:offset + n].to_numpy(np.float64)
    summary, res = _process(device, x, f"replay:{segment}")
    step = max(1, len(res.mse) // 1500)  # giảm số điểm gửi cho FE
    ae = res.ae_alarms if res.ae_alarms is not None else res.window_alarms
    return {**summary, "segment": segment, "offset": offset, "step": step,
            "mse": res.mse[::step].tolist(), "alarms": _block_any(ae, step),
            "nr_alarms": _block_any(res.nr_alarms, step) if res.nr_alarms is not None else None}


@app.get("/api/alerts")
def alerts(status: str | None = Query(None, pattern="^(open|acknowledged)$"), limit: int = Query(100, le=1000)):
    return STATE["repo"].list_alerts(status, limit)


@app.post("/api/alerts/{alert_id}/ack")
def ack(alert_id: int):
    if not STATE["repo"].ack_alert(alert_id):
        raise HTTPException(404, "Không có cảnh báo đang mở với id này")
    return {"ok": True}


@app.get("/api/batches")
def batches(limit: int = Query(50, le=500)):
    return STATE["repo"].list_batches(limit)


@app.get("/api/mtd/actions")
def mtd_actions(limit: int = Query(100, le=1000)):
    return STATE["repo"].list_mtd_actions(limit)


@app.post("/api/mtd/tick")
def mtd_tick():
    repo = STATE["repo"]
    devs = {d["name"]: d["id"] for d in repo.list_devices()}
    return {"created": STATE["mtd"].tick(devs)}


CK2_COLS = {"attacker": "Kẻ tấn công", "policy": "Chính sách", "asr": "ASR", "moves_per_100": "MTD/100 bước",
            "wasted_per_100": "MTD vô ích/100", "exposure_per_100": "Lộ diện VM·bước/100",
            "detect_delay_mean": "Trễ phát hiện (bước)"}
EXPERIMENT_TABLES = {
    # vòng 2: làm sau khi đã thấy kết quả vòng 1 (tailieu/docs/quy_trinh_vong2.md), bảng riêng, không đè vòng 1
    "ck1r2": ("ckr2_summary.csv",
              {"config": "Cấu hình", "params": "Tham số", "macro_f1": "macro-F1", "macro_f1_ci95": "±KTC95", "tpr": "TPR",
               "fpr": "FPR", "rec:gafgyt/tcp": "Recall tcp", "rec:gafgyt/udp": "Recall udp"}),
    "ck2r2": ("ck2r2_policies.csv", CK2_COLS),
    "ck3r2": ("ckr2_fl_summary.csv",
              {"aggregator": "Gộp", "attack": "Tấn công", "v3": "macro-F1 hệ V3 (client trung thực)", "v3_fpr": "FPR hệ V3",
               "ae": "macro-F1 AE đơn lẻ", "best_val": "val loss tốt nhất"}),
    # vòng 1: theo tiêu chí chốt trước
    "ck1": ("ck1_summary_by_config.csv",
            {"label": "Cấu hình", "params": "Tham số", "macro_f1_mean": "macro-F1", "macro_f1_ci95": "±KTC95",
             "tpr_mean": "TPR", "fpr_mean": "FPR", "rec:gafgyt/tcp": "Recall tcp", "rec:gafgyt/udp": "Recall udp"}),
    "ck2": ("ck2_policies.csv", CK2_COLS),
    "ck3": ("ck3_summary.csv",
            {"aggregator": "Gộp", "attack": "Tấn công", "macro_f1_mean": "macro-F1 (client trung thực)",
             "macro_f1_ci95": "±KTC95", "tpr_mean": "TPR", "fpr_mean": "FPR", "rounds_mean": "Số vòng"}),
    "gk": ("summary_by_config.csv",
           {"config": "Cấu hình", "n_seeds": "Seed", "params": "Tham số", "macro_f1_mean": "macro-F1",
            "macro_f1_ci95": "±KTC95", "tpr_mean": "TPR", "fpr_mean": "FPR", "f1_balanced_mean": "F1 cân bằng",
            "ws_mean": "ws* TB"}),
}
# Tên đọc được cho mã trong bảng vòng 2. Mã "data" ở vòng 2 là S1, khác kiểu đầu độc 1:1 cũng mang mã "data" ở vòng 1.
R2_NAMES = {
    "config": {"V1": "V1 AE nhẹ", "V1int8": "V1 int8", "V1int8+NR": "V3 = V1 int8 + NR (k = 50)", "V1+NR": "V1 + NR",
               "V3@k_vong1": "V3 với k* của vòng 1", "NR": "NR một mình", "V4v2": "V4 v2 = AE nhóm + độ hiếm",
               "V4v2+NR": "V4 v2 + NR", "V4v2_rec": "V4 v2 chỉ AE nhóm", "V4v2_rec+NR": "V4 v2 chỉ AE nhóm + NR",
               "V4v2_tail": "V4 v2 chỉ độ hiếm", "V4v2_tail+NR": "V4 v2 chỉ độ hiếm + NR"},
    "attack": {"none": "không", "data": "S1: trộn toàn bộ lưu lượng tấn công", "evade": "S2: thay model chung"},
}


@app.get("/api/experiments")
def experiments(which: str = Query("ck1", pattern="^(ck[123](r2)?|gk)$")):
    """Bảng tổng hợp: ck1 (bắt flood tcp/udp), ck2 (MTD vòng kín), ck3 (học liên kết), thêm đuôi r2 là vòng 2; gk (giữa kỳ)."""
    fname, cols = EXPERIMENT_TABLES[which]
    f = S.TABLES_DIR / fname
    if not f.exists():
        return [] if which != "gk" else STATE["repo"].list_experiments()
    df = pd.read_csv(f)
    if which.endswith("r2"):
        df = df.replace(R2_NAMES)
    df = df[[c for c in cols if c in df.columns]].rename(columns=cols).round(4)
    return df.replace({np.nan: None}).to_dict(orient="records")


# --------------------------------------------------------------------------- CK2: mạng giả lập + MTD vòng kín
POLICIES = {"none": (0, None), "time": (None, None), "event_V1": (0, "V1"), "event_V3": (0, "V3"),
            "hybrid_V1": (None, "V1"), "hybrid_V3": (None, "V3")}


def _emu_streams():
    if "emu" not in STATE:
        from nbaiot.mtd.emulation import load_bundle

        if not S.EMU_DIR.exists():
            raise HTTPException(503, "Chưa có gói mô phỏng (chạy ai/scripts/16_ck2_mtd_emulation.py)")
        STATE["emu"] = load_bundle(S.EMU_DIR)
    return STATE["emu"]


@app.get("/api/emulation")
def emulation(policy: str = Query("hybrid_V3", pattern="^(none|time|event_V1|event_V3|hybrid_V1|hybrid_V3)$"),
              attacker: str = Query("evasive", pattern="^(mixed|evasive)$"),
              period: int = Query(60, ge=1, le=1000), technique: str = Query("SD", pattern="^(S|D|SD)$"),
              seed: int = Query(7, ge=0, le=1_000_000), horizon: int = Query(400, ge=20, le=1000)):
    """Chạy MỘT lần mô phỏng vòng kín (topology THARM của bài báo, lưu lượng N-BaIoT phát lại, bộ phát hiện thật)
    và trả về diễn biến từng bước để dashboard vẽ lại. Không tác động mạng thật."""
    from nbaiot.mtd.emulation import VM_DEVICE, EmuConfig, Policy, run_episode

    per, det = POLICIES[policy]
    pol = Policy(policy, period=period if per is None else per, detector=det, technique=technique)
    r = run_episode(_emu_streams(), pol, EmuConfig(horizon=horizon), np.random.default_rng([2026, seed]),
                    attacker, trace=True)
    timeline = r.pop("timeline")
    return {"policy": policy, "attacker": attacker, "period": pol.period, "technique": technique, "seed": seed,
            "horizon": horizon, "summary": r, "vm_device": VM_DEVICE, "timeline": timeline}


@app.get("/")
def index():
    return FileResponse(S.FRONTEND_DIR / "index.html")


app.mount("/static", StaticFiles(directory=S.FRONTEND_DIR), name="static")
