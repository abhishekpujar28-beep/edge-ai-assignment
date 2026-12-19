"""Focused, physical f32 loss diagnosis; preserves earlier result files."""

import argparse
import json
from pathlib import Path

import numpy as np

from board_link import Board
from team_audio import get_clip


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("port")
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    x = get_clip(18, 0, fs=16000, antialias=True)
    payload = np.asarray(x, dtype="<f4").tobytes()
    tests = [("speed0_p64", 0, 64), ("speed0_p320", 0, 320),
             ("speed0_p1024", 0, 1024), ("speed1_p320", 1, 320)]
    rows = []
    b = Board(args.port, baud=921600, timeout=8.0)
    try:
        for name, speed, packet in tests:
            r = b.stream(payload, fs=16000, fmt="f32", scale=1.0,
                         feat=False, store="none", speed=speed,
                         samples_per_packet=packet)
            rows.append({"name": name, "speed": speed, "samples_per_packet": packet,
                         "send_seconds": r["send_seconds"], "packets_sent": r["packets_sent"],
                         "board": r["board"]})
    finally:
        b.close()
    Path(args.output).write_text(json.dumps({"port": args.port, "tests": rows}, indent=2), encoding="utf-8")
    for row in rows:
        print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
