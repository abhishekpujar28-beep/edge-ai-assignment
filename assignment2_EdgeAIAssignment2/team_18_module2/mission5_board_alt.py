"""Mission 5 alternate board settings; store=none and no firmware changes."""

import json
import zlib
import argparse
from pathlib import Path

import numpy as np

from board_link import Board
from team_audio import clip_list, get_clip


ROOT = Path(__file__).resolve().parent
TEAM = 18


def run(port: str, name: str, fs: int, antialias: bool, scale: float) -> dict:
    clips = [get_clip(TEAM, cid, fs=fs, antialias=antialias) for cid, _ in clip_list(TEAM)]
    x = np.concatenate(clips).astype(np.float32)
    q = np.clip(np.rint(x / scale * 127.0), -128, 127).astype(np.int8)
    payload = q.tobytes()
    b = Board(port, baud=921600, timeout=15.0)
    try:
        info = b.info()
        if not b.ping():
            raise RuntimeError("COM8 PING failed")
        r = b.stream(payload, fs=fs, fmt="i8", scale=scale, win=480, hop=320,
                     nfft=512, mels=40, mfcc=0, feat=True, store="none",
                     speed=1.0, samples_per_packet=320)
    finally:
        b.close()
    arrays = {k: r[k] for k in ("features", "first_sample", "frame_numbers", "compute_us", "lag_s")}
    np.savez(ROOT / f"mission5_{port.lower()}_{name}_board.npz", **arrays)
    board = r["board"] or {}
    out = {
        "name": name, "port": port, "fs": fs, "antialias": antialias, "scale": scale,
        "payload_bytes": len(payload), "payload_crc32": f"{zlib.crc32(payload) & 0xffffffff:08x}",
        "packets_sent": int(r["packets_sent"]), "expected_features": int(r["expected_features"]),
        "received_features": int(len(r["features"])), "lost_features": int(r["lost_features"]),
        "bad_crc_back": int(r["bad_crc_back"]), "compute_us_mean": float(r["compute_us"].mean()) if len(r["compute_us"]) else None,
        "info": info, "board": board,
    }
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="COM8")
    args = ap.parse_args()
    results = [run(args.port, "int8_s05_16k_filtered", 16000, True, 0.5),
               run(args.port, "int8_s1_8k_unfiltered", 8000, False, 1.0)]
    (ROOT / f"mission5_board_alt_{args.port.lower()}_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
