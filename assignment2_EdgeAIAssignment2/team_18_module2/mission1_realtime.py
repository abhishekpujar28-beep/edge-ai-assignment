"""Mission 1 real-time feasibility checks on a physical board port."""

import argparse
import json
from pathlib import Path

import numpy as np

from board_link import Board
from team_audio import get_clip


def pack(x: np.ndarray, fmt: str) -> bytes:
    if fmt == "f32":
        return np.asarray(x, dtype="<f4").tobytes()
    if fmt == "i16":
        return np.clip(np.rint(x * 32767), -32768, 32767).astype("<i2").tobytes()
    return np.clip(np.rint(x * 127), -128, 127).astype("<i1").tobytes()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("port")
    ap.add_argument("--team", type=int, default=18)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    tests = [(16000, "f32"), (16000, "i16"), (16000, "i8"), (8000, "i16"), (8000, "i8")]
    rows = []
    board = Board(args.port, baud=921600, timeout=8.0)
    try:
        for fs, fmt in tests:
            x = get_clip(args.team, 0, fs=fs, antialias=True)
            payload = pack(x, fmt)
            r = board.stream(payload, fs=fs, fmt=fmt, scale=1.0, feat=False,
                             store="none", speed=1.0, samples_per_packet=320)
            rows.append({
                "fs": fs, "fmt": fmt, "payload_bytes": len(payload),
                "audio_seconds": r["audio_seconds"], "send_seconds": r["send_seconds"],
                "packets_sent": r["packets_sent"], "board": r["board"],
            })
    finally:
        board.close()
    Path(args.output).write_text(json.dumps({"port": args.port, "tests": rows}, indent=2, default=str), encoding="utf-8")
    for row in rows:
        print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
