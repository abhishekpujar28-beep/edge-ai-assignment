"""Mission 2 all-clip PSRAM -> LittleFS persistence experiment."""

import argparse
import json
import time
import zlib
from pathlib import Path

import numpy as np

from board_link import Board
from team_audio import clip_list, get_clip


def make_payload(team: int) -> bytes:
    parts = []
    for clip_id, _label in clip_list(team):
        x = get_clip(team, clip_id, fs=16000, antialias=True)
        q = np.clip(np.rint(x * 127), -128, 127).astype(np.int8)
        parts.append(q.tobytes())
    return b"".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="COM8")
    ap.add_argument("--team", type=int, default=18)
    args = ap.parse_args()

    payload = make_payload(args.team)
    payload_path = Path(f"team_{args.team:02d}_all144_i8_s1_payload.bin")
    payload_path.write_bytes(payload)
    original_crc = zlib.crc32(payload) & 0xFFFFFFFF
    expected_samples = 144 * 16000
    expected_packets = (len(payload) + 1024 - 1) // 1024
    result = {
        "team": args.team,
        "port": args.port,
        "format": "i8",
        "scale": 1.0,
        "fs": 16000,
        "antialias": True,
        "clips": 144,
        "payload_bytes": len(payload),
        "expected_samples": expected_samples,
        "expected_data_packets": expected_packets,
        "payload_file": str(payload_path),
        "payload_crc32": f"{original_crc:08x}",
    }

    b = Board(args.port, baud=921600, timeout=10.0)
    try:
        result["info_before"] = b.info()
        result["ping"] = b.ping()
        if not result["ping"]:
            raise RuntimeError("PING failed")
        t0 = time.perf_counter()
        stream = b.stream(payload, fs=16000, fmt="i8", scale=1.0,
                          feat=False, store="psram", max_bytes=len(payload),
                          speed=4.0, samples_per_packet=1024)
        result["stream_seconds"] = time.perf_counter() - t0
        result["stream"] = {k: v for k, v in stream.items() if k not in ("features",)}
        board = stream["board"] or {}
        integrity = {
            "samples_match": board.get("samples") == expected_samples,
            "stored_bytes_match": board.get("stored") == len(payload),
            "packets_match": board.get("frames_ok") == expected_packets + 1,
            "bad_crc_zero": board.get("bad_crc") == 0,
            "seq_gaps_zero": board.get("seq_gaps") == 0,
            "store_full_zero": board.get("store_full") == 0,
        }
        result["integrity"] = integrity
        if not all(integrity.values()):
            raise RuntimeError(f"stream integrity failed: {integrity}")

        result["save"] = b.save()
        result["flash_crc"] = b.crc("flash")
        result["flash_size_matches"] = result["flash_crc"].get("n") == len(payload)
        result["save_crc_matches"] = result["save"].get("crc") == original_crc
        result["safe_to_unplug"] = bool(result["flash_size_matches"] and result["save_crc_matches"])
    finally:
        b.close()

    out = Path("mission2_persistence_pre_powercycle.json")
    out.write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    print(json.dumps(result, indent=2, default=str))
    print(f"Wrote {out}")
    return 0 if result.get("safe_to_unplug") else 2


if __name__ == "__main__":
    raise SystemExit(main())
