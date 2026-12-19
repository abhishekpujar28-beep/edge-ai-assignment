"""Measure the required Mission 3 alternate feature configurations."""

import json
from pathlib import Path

import numpy as np

from board_link import Board
from mission3_reference_template import features


PAYLOAD = Path("../mission3_10s_team18_i8_s1_payload.bin")


def run(port: str, name: str, win: int, hop: int, mfcc: int) -> dict:
    raw = PAYLOAD.read_bytes()
    q = np.frombuffer(raw, dtype=np.int8)
    reconstructed = q.astype(np.float32) / 127.0
    reference = features(reconstructed, win=win, hop=hop, mfcc=mfcc)
    b = Board(port, baud=921600, timeout=15.0)
    try:
        result = b.stream(raw, fs=16000, fmt="i8", scale=1.0,
                          win=win, hop=hop, nfft=512, mels=40, mfcc=mfcc,
                          feat=True, store="none", speed=1.0,
                          samples_per_packet=320)
    finally:
        b.close()

    indices = result["first_sample"] // hop
    delta = result["features"] - reference[indices]
    summary = result["board"] or {}
    compute = result["compute_us"]
    lag = result["lag_s"]
    return {
        "port": port,
        "test": name,
        "win": win,
        "hop": hop,
        "mfcc": mfcc,
        "expected_features": int(result["expected_features"]),
        "received_features": int(len(result["features"])),
        "lost_features": int(result["lost_features"]),
        "compute_us_min": int(compute.min()) if len(compute) else None,
        "compute_us_mean": float(compute.mean()) if len(compute) else None,
        "compute_us_max": int(compute.max()) if len(compute) else None,
        "lag_s_mean": float(lag.mean()) if len(lag) else None,
        "lag_s_max": float(lag.max()) if len(lag) else None,
        "feature_bytes_per_audio_second": float(len(result["features"]) * (13 + 8 + 4 * (mfcc or 40)) / 10.0),
        "bad_crc_back": int(result["bad_crc_back"]),
        "board": summary,
        "max_abs_db": float(np.max(np.abs(delta))) if len(delta) else None,
        "within_0p05_db": bool(len(delta) and np.max(np.abs(delta)) <= 0.05),
    }


def flash_check(port: str) -> dict:
    b = Board(port, baud=921600, timeout=15.0)
    try:
        return {"port": port, "info": b.info(), "crc_flash": b.crc("flash")}
    finally:
        b.close()


def main() -> int:
    results = []
    for port in ("COM7", "COM8"):
        results.append(run(port, "win25_hop10_logmel", 400, 160, 0))
        results.append(run(port, "mfcc13", 480, 320, 13))
    evidence = {"variants": results, "flash": [flash_check("COM7"), flash_check("COM8")]}
    Path("mission3_variant_results.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    print(json.dumps(evidence, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
