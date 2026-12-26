"""Bộ nhớ đệm dữ liệu đã chia + chuẩn hóa cho vòng 2 (đọc bằng mmap để nhiều process dùng chung).

Nội dung đúng bằng `pipeline.load_split(cfg, device, seed)`: phép chia theo thời gian không phụ thuộc seed nên một bản
đệm dùng được cho mọi seed. Thư mục đệm nằm ở .tmp/cache_v2 (xóa lúc nào cũng được, tự tạo lại).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .config import ROOT
from .pipeline import DeviceData, load_split
from .scaling import ZScaler

CACHE = ROOT / ".tmp" / "cache_v2"


def build(cfg: dict, device: str) -> Path:
    d = CACHE / device
    if (d / "info.json").exists():
        return d
    if cfg["split"]["method"] != "chronological" or cfg["normalization"] != "per_device":
        raise ValueError("cache_v2 chỉ dùng cho chia theo thời gian + chuẩn hóa theo thiết bị")
    dd = load_split(cfg, device, 0)
    d.mkdir(parents=True, exist_ok=True)
    np.save(d / "train.npy", dd.train)
    np.save(d / "opt.npy", dd.opt)
    for k, v in dd.test.items():
        np.save(d / ("test__" + k.replace("/", "__") + ".npy"), v)
    dd.scaler.save(d / "scaler.json")
    (d / "info.json").write_text(json.dumps(dd.info), encoding="utf-8")     # ghi cuối = đánh dấu hoàn tất
    return d


def load(cfg: dict, device: str, test: bool = True) -> DeviceData:
    d = build(cfg, device)
    info = json.loads((d / "info.json").read_text(encoding="utf-8"))
    seg = {k: np.load(d / ("test__" + k.replace("/", "__") + ".npy"), mmap_mode="r") for k in info["n_test"]} if test else {}
    return DeviceData(device, np.load(d / "train.npy"), np.load(d / "opt.npy"), seg, info, ZScaler.load(d / "scaler.json"))
