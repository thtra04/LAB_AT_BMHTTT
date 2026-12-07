"""Test phần backend cuối kỳ: gói V3 có NR, mô phỏng MTD vòng kín (CK2), bảng thí nghiệm CK."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(PROJECT / "ai" / "src"))
pytest.importorskip("tensorflow")
pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from nbaiot.data import COLUMNS  # noqa: E402
from nbaiot.novelty import FRESH_IDX  # noqa: E402

DEV = "Fake_NR_Device"


def _bundle(root: Path, nr: dict | None) -> Path:
    import keras

    from nbaiot.models import build_autoencoder
    from nbaiot.quantize import to_tflite

    keras.utils.set_random_seed(0)
    rng = np.random.default_rng(0)
    x = rng.normal(0, 1, (3000, 115)).astype(np.float32)
    m = build_autoencoder(115, [16, 4])
    m.compile("adam", "mse")
    m.fit(x, x, epochs=3, batch_size=128, verbose=0)
    blob = to_tflite(m, "int8", rep_data=x)
    b = root / "deploy" / DEV
    b.mkdir(parents=True)
    (b / "model.tflite").write_bytes(blob)
    (b / "scaler.json").write_text(json.dumps({"device": DEV, "mean": [0.0] * 115, "std": [1.0] * 115}))
    mse = np.mean((m.predict(x, verbose=0) - x) ** 2, axis=1)
    meta = {"device": DEV, "variant": "V3-test", "quant_mode": "int8", "input_dim": 115, "params": 0,
            "feature_columns": COLUMNS, "threshold": float(mse.mean() + 3 * mse.std()), "window_size": 5,
            "size_bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()}
    if nr is not None:
        meta["nr"] = nr
    (b / "meta.json").write_text(json.dumps(meta))
    proc = root / "processed" / DEV
    proc.mkdir(parents=True)
    ben = rng.normal(0, 1, (3000, 115))
    ben[:, FRESH_IDX] = 20.0                                   # benign: nguồn đã quen
    pd.DataFrame(ben, columns=COLUMNS).astype(np.float32).to_parquet(proc / "benign.parquet")
    flood = rng.normal(0, 1, (600, 115))                       # giống benign với AE …
    flood[:, FRESH_IDX] = 1.0                                  # … nhưng mọi gói đều từ nguồn mới (giả mạo IP)
    pd.DataFrame(flood, columns=COLUMNS).astype(np.float32).to_parquet(proc / "gafgyt__tcp.parquet")
    return root


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    root = _bundle(tmp_path_factory.mktemp("be_ck"), {"col_index": FRESH_IDX, "raw_thr": 1.5, "n": 50, "k": 5})
    from backend.app import main

    main.S.PROCESSED_DIR = root / "processed"
    main.STATE.clear()
    main.init_state(deploy_dir=root / "deploy", db_path=root / "t.sqlite3")
    with TestClient(main.app) as c:
        yield c


def test_nr_catches_spoofed_flood_that_ae_misses(client):
    r = client.post(f"/api/replay/{DEV}", params={"segment": "gafgyt/tcp", "n": 400}).json()
    assert r["n_alarm_nr"] > 300 and r["alarm_reason"] in ("NR", "AE+NR")
    assert r["n_fresh"] == 400 and r["nr_k"] == 5 and r["variant"] == "V3-test"
    assert len(r["nr_alarms"]) == len(r["alarms"])
    mtd = client.get("/api/mtd/actions").json()
    assert any("kích hoạt: NR" in m["detail"] or "kích hoạt: AE+NR" in m["detail"] for m in mtd)


def test_nr_quiet_on_benign(client):
    r = client.post(f"/api/replay/{DEV}", params={"segment": "benign", "n": 500}).json()
    assert r["n_alarm_nr"] == 0 and r["n_fresh"] == 0


def test_detect_alarm_length_is_per_sample(client):
    x = np.random.default_rng(2).normal(0, 1, (30, 115))
    x[:, FRESH_IDX] = 1.0
    r = client.post("/api/detect", json={"device": DEV, "features": x.tolist()}).json()
    assert r["n_windows"] == 30 and r["n_alarm_nr"] == 30 - 5 + 1


def test_bad_nr_meta_rejected(tmp_path):
    from backend.app.detector import BundleError, DeviceDetector

    root = _bundle(tmp_path, {"col_index": 999, "raw_thr": 1.5, "n": 50, "k": 5})
    with pytest.raises(BundleError):
        DeviceDetector(root / "deploy" / DEV)


def test_emulation_endpoint(client, tmp_path):
    from backend.app import main
    from nbaiot.mtd.emulation import VM_DEVICE, DeviceStreams, save_bundle

    rng = np.random.default_rng(3)
    st = {}
    for d in VM_DEVICE.values():
        n = 5000
        ae = {"benign": np.zeros(n, bool), "opt": np.zeros(2000, bool), "gafgyt/tcp": np.zeros(n, bool),
              "mirai/syn": rng.random(n) < 0.95}
        fr = {"benign": np.zeros(n, bool), "opt": np.zeros(2000, bool), "gafgyt/tcp": np.ones(n, bool),
              "mirai/syn": np.zeros(n, bool)}
        ds = DeviceStreams(ae, fr, 10, 50, 5)
        ds.confirm = {"V1": 1, "V3": 1}
        st[d] = ds
    save_bundle(st, tmp_path / "emu")
    main.S.EMU_DIR = tmp_path / "emu"
    main.STATE.pop("emu", None)
    r = client.get("/api/emulation", params={"policy": "hybrid_V3", "attacker": "evasive", "horizon": 80})
    assert r.status_code == 200
    body = r.json()
    assert body["timeline"][0]["t"] == -1 and "edges" in body["timeline"][0]["graph"]
    assert {"success", "moves", "wasted_moves"} <= set(body["summary"])
    assert client.get("/api/emulation", params={"policy": "rm -rf"}).status_code == 422
    assert client.get("/api/emulation", params={"horizon": 10**6}).status_code == 422


def test_experiments_which(client):
    assert client.get("/api/experiments", params={"which": "ck1"}).status_code == 200
    assert client.get("/api/experiments", params={"which": "x"}).status_code == 422
