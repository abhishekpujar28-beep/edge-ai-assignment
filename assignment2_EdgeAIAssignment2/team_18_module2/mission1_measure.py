"""Mission 1 measurements for one currently available board port.

This performs real board transfers with features and storage disabled. It does
not fabricate a result for a port that is not connected.
"""

import argparse
import json
import time
from pathlib import Path

import numpy as np

from board_link import Board
from team_audio import get_clip


def payload_for(x: np.ndarray, fmt: str) -> bytes:
    if fmt == "f32":
        return np.asarray(x, dtype="<f4").tobytes()
    if fmt == "i16":
        return np.clip(np.rint(x * 32767), -32768, 32767).astype("<i2").tobytes()
    if fmt == "i8":
        return np.clip(np.rint(x * 127), -128, 127).astype("i1").tobytes()
    raise ValueError(fmt)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("port")
    parser.add_argument("--team", type=int, default=18)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    x = get_clip(args.team, 0, fs=16000, antialias=True)
    results = {
        "port": args.port,
        "team": args.team,
        "started_unix": time.time(),
        "format_tests": [],
        "packet_tests": [],
        "baud_tests": [],
    }

    board = Board(args.port, baud=921600, timeout=5.0)
    try:
        results["info"] = board.info()
        payload_i16 = payload_for(x, "i16")
        current_baud = 921600
        for baud in (115200, 921600, 2000000):
            if baud != current_baud:
                board.set_baud(baud)
                current_baud = baud
            r = board.stream(
                payload_i16, fs=16000, fmt="i16", scale=1.0,
                feat=False, store="none", speed=0, samples_per_packet=320,
            )
            results["baud_tests"].append({
                "baud": baud,
                "payload_bytes": len(payload_i16),
                "packets_sent": r["packets_sent"],
                "send_seconds": r["send_seconds"],
                "effective_payload_bytes_per_second": len(payload_i16) / max(r["send_seconds"], 1e-9),
                "board": r["board"],
            })
        if current_baud != 921600:
            board.set_baud(921600)
        for fmt in ("f32", "i16", "i8"):
            payload = payload_for(x, fmt)
            r = board.stream(
                payload, fs=16000, fmt=fmt, scale=1.0,
                feat=False, store="none", speed=0, samples_per_packet=320,
            )
            results["format_tests"].append({
                "fmt": fmt,
                "payload_bytes": len(payload),
                "packets_sent": r["packets_sent"],
                "send_seconds": r["send_seconds"],
                "effective_payload_bytes_per_second": len(payload) / max(r["send_seconds"], 1e-9),
                "board": r["board"],
            })

        payload = payload_for(x, "i16")
        for packet_samples in (8, 64, 320, 1024):
            r = board.stream(
                payload, fs=16000, fmt="i16", scale=1.0,
                feat=False, store="none", speed=0,
                samples_per_packet=packet_samples,
            )
            results["packet_tests"].append({
                "samples_per_packet": packet_samples,
                "frame_bytes": packet_samples * 2 + 13,
                "packets_sent": r["packets_sent"],
                "send_seconds": r["send_seconds"],
                "effective_payload_bytes_per_second": len(payload) / max(r["send_seconds"], 1e-9),
                "board": r["board"],
            })
    finally:
        board.close()

    out = Path(args.output or f"mission1_{args.port.lower()}_results.json")
    out.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    print(f"Wrote {out}")
    for row in results["format_tests"]:
        print(row["fmt"], row["effective_payload_bytes_per_second"], row["board"])
    for row in results["baud_tests"]:
        print("baud", row["baud"], row["effective_payload_bytes_per_second"], row["board"])
    for row in results["packet_tests"]:
        print("packet", row["samples_per_packet"], row["effective_payload_bytes_per_second"], row["board"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
