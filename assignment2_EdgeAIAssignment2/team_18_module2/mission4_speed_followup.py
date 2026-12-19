"""Mission 4 COM7 speed sweep continuation."""

import json
from pathlib import Path

from mission4_experiments import summarize_stream


def main() -> int:
    payload = Path("mission4_team18_all144_i8_s1_payload.bin").read_bytes()
    results = []
    for speed in (32.0, 64.0, 128.0):
        result, _ = summarize_stream("COM7", f"speed_{speed:g}", payload, speed)
        results.append(result)
        print(json.dumps(result, indent=2))
    Path("mission4_speed_followup.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
