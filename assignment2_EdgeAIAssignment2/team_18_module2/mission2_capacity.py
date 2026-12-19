"""Measure actual board allocation limits without fabricating a recording."""

import argparse
import json
from pathlib import Path

from board_link import Board


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="COM8")
    ap.add_argument("--output", default="mission2_capacity_results.json")
    args = ap.parse_args()
    candidates = [128_000, 192_000, 200_000, 204_000, 205_000, 220_000,
                  230_000, 233_000, 234_000, 1_000_000, 3_000_000,
                  8_000_000, 8_200_000, 8_257_000, 8_257_524, 8_260_000, 8_300_000]
    result = {"port": args.port, "info": {}, "tests": []}
    b = Board(args.port, baud=921600, timeout=8.0)
    try:
        result["info"] = b.info()
        for where in ("sram", "psram"):
            for want in candidates:
                row = {"where": where, "requested_bytes": want}
                try:
                    r = b.stream(b"\0\0", fs=16000, fmt="i16", scale=1.0,
                                 feat=False, store=where, max_bytes=want,
                                 speed=0, samples_per_packet=1)
                    row.update({"allocated": True, "board": r["board"]})
                    b.free()
                except Exception as exc:
                    row.update({"allocated": False, "error": str(exc)})
                result["tests"].append(row)
                print(row)
    finally:
        b.close()
    Path(args.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
