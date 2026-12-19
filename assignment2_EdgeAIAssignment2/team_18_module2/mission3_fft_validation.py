"""Post-upload FFT validation; does not implement the FFT or alter firmware."""

import argparse
import json
from pathlib import Path

import numpy as np

from board_link import Board
from mission3_reference_template import features


def pack_i8(x: np.ndarray) -> tuple[bytes, np.ndarray]:
    q = np.clip(np.rint(x * 127.0), -128, 127).astype(np.int8)
    return q.tobytes(), q.astype(np.float32) / 127.0


def run_one(port: str, name: str, payload: bytes, reconstructed: np.ndarray) -> dict:
    board = Board(port, baud=921600, timeout=15.0)
    try:
        if not board.ping():
            raise RuntimeError(f"PING failed on {port}")
        info = board.info()
        result = board.stream(payload, fs=16000, fmt="i8", scale=1.0,
                              win=480, hop=320, nfft=512, mels=40, mfcc=0,
                              feat=True, store="none", speed=1.0,
                              samples_per_packet=320)
    finally:
        board.close()

    reference = features(reconstructed)
    if len(result["features"]):
        indices = result["first_sample"] // 320
        delta = result["features"] - reference[indices]
        max_abs = float(np.max(np.abs(delta)))
        mean_abs = float(np.mean(np.abs(delta)))
    else:
        max_abs = None
        mean_abs = None
    summary = result["board"] or {}
    return {
        "port": port,
        "test": name,
        "info": info,
        "expected_features": int(result["expected_features"]),
        "received_features": int(len(result["features"])),
        "lost_before_timeout": int(result["lost_features"]),
        "compute_us": result["compute_us"].tolist(),
        "lag_s": result["lag_s"].tolist(),
        "bad_crc_back": int(result["bad_crc_back"]),
        "board_summary": summary,
        "max_abs_db": max_abs,
        "mean_abs_db": mean_abs,
        "within_0p05_db": max_abs is not None and max_abs <= 0.05,
        "reconstruction": "q.astype(np.float32) / 127.0",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ports", nargs="+", default=["COM7", "COM8"])
    ap.add_argument("--payload", default="../mission3_10s_team18_i8_s1_payload.bin")
    ap.add_argument("--out", default="mission3_fft_validation_results.json")
    args = ap.parse_args()

    tests = {
        "zero": np.zeros(480, dtype=np.float32),
        "impulse": np.r_[np.array([1.0], dtype=np.float32), np.zeros(479, dtype=np.float32)],
        "sine_1khz": 0.5 * np.sin(2 * np.pi * 1000 * np.arange(480) / 16000),
    }
    payload_path = Path(args.payload)
    tests["saved_team18_payload"] = np.fromfile(payload_path, dtype=np.int8).astype(np.float32) / 127.0

    evidence = []
    for port in args.ports:
        for name, signal in tests.items():
            packed, reconstructed = pack_i8(signal)
            evidence.append(run_one(port, name, packed, reconstructed))
    Path(args.out).write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    print(json.dumps(evidence, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
