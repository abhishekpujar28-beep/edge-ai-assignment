"""Mission 2 post-power-cycle LittleFS readback and byte comparison."""

import argparse
import json
import time
import zlib
from pathlib import Path

from board_link import Board


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="COM8")
    ap.add_argument("--payload", default="team_18_all144_i8_s1_payload.bin")
    args = ap.parse_args()

    original_path = Path(args.payload)
    original = original_path.read_bytes()
    original_crc = zlib.crc32(original) & 0xFFFFFFFF
    result = {"port": args.port, "original_bytes": len(original),
              "original_crc": f"{original_crc:08x}"}

    b = Board(args.port, baud=921600, timeout=15.0)
    try:
        result["ping"] = b.ping()
        result["info"] = b.info()
        result["psram_crc"] = b.crc("psram")
        result["psram_recording_gone"] = result["psram_crc"].get("n") == 0
        t0 = time.perf_counter()
        recovered = b.dump("flash")
        result["dump_seconds"] = time.perf_counter() - t0
    finally:
        b.close()

    recovered_path = Path("team_18_flash_recovered_post_powercycle.bin")
    recovered_path.write_bytes(recovered)
    recovered_crc = zlib.crc32(recovered) & 0xFFFFFFFF
    result["recovered_file"] = str(recovered_path)
    result["recovered_bytes"] = len(recovered)
    result["recovered_crc"] = f"{recovered_crc:08x}"
    result["size_matches"] = len(recovered) == 2_304_000
    result["crc_matches"] = recovered_crc == original_crc == 0xB24C1E73
    result["bytewise_matches"] = recovered == original
    result["all_pass"] = all((result["ping"], result["psram_recording_gone"],
                               result["size_matches"], result["crc_matches"],
                               result["bytewise_matches"]))

    out = Path("mission2_post_powercycle_results.json")
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Wrote {out}")
    return 0 if result["all_pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
