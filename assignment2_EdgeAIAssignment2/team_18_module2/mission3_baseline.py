"""Mission 3 baseline board measurement; does not implement or optimize features."""

import argparse
import json
import time
import zlib
from pathlib import Path

import numpy as np

from board_link import Board
from team_audio import get_clip


CLIP_IDS_10S = (0, 24, 48, 72, 96, 120, 1, 25, 49, 73)


def make_payload(team: int) -> bytes:
    parts = []
    for clip_id in CLIP_IDS_10S:
        x = get_clip(team, clip_id, fs=16000, antialias=True)
        q = np.clip(np.rint(x * 127), -128, 127).astype(np.int8)
        parts.append(q.tobytes())
    return b"".join(parts)


def run(port: str, payload: bytes, out_prefix: str) -> dict:
    b = Board(port, baud=921600, timeout=15.0)
    try:
        info = b.info()
        if not b.ping():
            raise RuntimeError(f"PING failed on {port}")
        t0 = time.perf_counter()
        r = b.stream(payload, fs=16000, fmt="i8", scale=1.0,
                     win=480, hop=320, nfft=512, mels=40, mfcc=0,
                     feat=True, store="none", speed=1.0,
                     samples_per_packet=320)
        elapsed = time.perf_counter() - t0
    finally:
        b.close()

    features_path = Path(f"{out_prefix}_features.npz")
    np.savez(features_path, features=r["features"], first_sample=r["first_sample"],
             compute_us=r["compute_us"], lag_s=r["lag_s"],
             frame_numbers=r["frame_numbers"])
    board = r["board"] or {}
    expected = 1 + (160000 - 480) // 320
    feature_wire_bytes = len(r["features"]) * (13 + 8 + 4 * 40)
    result = {
        "port": port, "info": info, "clip_ids": CLIP_IDS_10S,
        "payload_bytes": len(payload), "payload_crc32": f"{zlib.crc32(payload) & 0xffffffff:08x}",
        "expected_features": expected, "actual_features": len(r["features"]),
        "lost_features": r["lost_features"], "compute_us": r["compute_us"],
        "lag_s": r["lag_s"], "bad_crc_back": r["bad_crc_back"],
        "board": board, "elapsed_s": elapsed,
        "feature_wire_bytes": feature_wire_bytes,
        "feature_wire_bytes_per_audio_second": feature_wire_bytes / 10.0,
        "features_file": str(features_path),
    }
    Path(f"{out_prefix}_results.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", type=int, default=18)
    ap.add_argument("--ports", nargs="+", default=["COM7", "COM8"])
    args = ap.parse_args()
    payload = make_payload(args.team)
    Path("mission3_10s_team18_i8_s1_payload.bin").write_bytes(payload)
    for port in args.ports:
        result = run(port, payload, f"mission3_baseline_{port.lower()}")
        print(json.dumps({k: v for k, v in result.items() if k not in ("compute_us", "lag_s")}, indent=2, default=str))
        print("compute_us:", result["compute_us"])
        print("lag_s:", result["lag_s"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
