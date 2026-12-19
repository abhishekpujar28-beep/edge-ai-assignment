"""Compare saved baseline board features with the NumPy reference."""

import json
from pathlib import Path

import numpy as np

from mission3_reference_template import features


def compare(port: str, payload_path: Path, board_path: Path) -> dict:
    q = np.fromfile(payload_path, dtype=np.int8)
    reconstructed = q.astype(np.float32) / 127.0
    reference = features(reconstructed)
    saved = np.load(board_path)
    indices = saved["first_sample"].astype(np.int64) // 320
    delta = saved["features"] - reference[indices]
    result = {
        "port": port,
        "payload_samples": int(q.size),
        "reference_shape": list(reference.shape),
        "board_shape": list(saved["features"].shape),
        "first_sample_alignment_valid": bool(np.all(indices * 320 == saved["first_sample"])),
        "max_abs_db": float(np.max(np.abs(delta))),
        "mean_abs_db": float(np.mean(np.abs(delta))),
        "rmse_db": float(np.sqrt(np.mean(delta * delta))),
        "within_0p05_db": bool(np.max(np.abs(delta)) <= 0.05),
        "reconstruction": "int8 q converted with q.astype(np.float32) / 127.0",
    }
    return result


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    payload = root / "mission3_10s_team18_i8_s1_payload.bin"
    results = [
        compare("COM7", payload, Path("mission3_baseline_com7_features.npz")),
        compare("COM8", payload, root / "mission3_baseline_com8_features.npz"),
    ]
    Path("mission3_reference_comparison.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8"
    )
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
