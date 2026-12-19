"""Mission 4 physical experiments for Team 18; all streams use store=none."""

import argparse
import json
import time
import zlib
from pathlib import Path

import numpy as np

from board_link import Board
from team_audio import clip_list, get_clip


TEAM = 18
FS = 16000
PACKET_SAMPLES = 320
TOTAL_SAMPLES = 144 * FS


def make_payload() -> tuple[bytes, list[tuple[int, str]]]:
    clips = clip_list(TEAM)
    parts = []
    for clip_id, _label in clips:
        x = get_clip(TEAM, clip_id, fs=FS, antialias=True)
        q = np.clip(np.rint(x * 127.0), -128, 127).astype(np.int8)
        parts.append(q.tobytes())
    payload = b"".join(parts)
    if len(payload) != TOTAL_SAMPLES:
        raise RuntimeError(f"unexpected payload size {len(payload)}")
    return payload, clips


def summarize_stream(port: str, name: str, payload: bytes, speed: float,
                     skip: tuple[int, ...] = ()) -> tuple[dict, dict]:
    b = Board(port, baud=921600, timeout=15.0)
    try:
        info = b.info()
        if not b.ping():
            raise RuntimeError(f"PING failed on {port}")
        t0 = time.perf_counter()
        r = b.stream(payload, fs=FS, fmt="i8", scale=1.0,
                     win=480, hop=320, nfft=512, mels=40, mfcc=0,
                     feat=True, store="none", speed=speed,
                     samples_per_packet=PACKET_SAMPLES, skip=skip)
        elapsed = time.perf_counter() - t0
    finally:
        b.close()

    board = r["board"] or {}
    data = {
        "port": port, "name": name, "speed": speed, "skip": list(skip),
        "info": info, "payload_bytes": len(payload),
        "payload_crc32": f"{zlib.crc32(payload) & 0xffffffff:08x}",
        "packets_expected": len(payload) // PACKET_SAMPLES,
        "packets_sent": int(r["packets_sent"]),
        "samples_expected": TOTAL_SAMPLES,
        "samples_received_features_stream": int(board.get("samples", 0)),
        "expected_features": int(r["expected_features"]),
        "received_features": int(len(r["features"])),
        "lost_features_before_timeout": int(r["lost_features"]),
        "bad_crc_back": int(r["bad_crc_back"]),
        "elapsed_s": elapsed,
        "audio_seconds": float(r["audio_seconds"]),
        "feature_bytes_received": int(len(r["features"]) * 181),
        "feature_bytes_per_audio_second": float(len(r["features"]) * 181 / 144.0),
        "compute_us_min": int(r["compute_us"].min()) if len(r["compute_us"]) else None,
        "compute_us_mean": float(r["compute_us"].mean()) if len(r["compute_us"]) else None,
        "compute_us_max": int(r["compute_us"].max()) if len(r["compute_us"]) else None,
        "lag_s_max": float(r["lag_s"].max()) if len(r["lag_s"]) else None,
        "board": board,
    }
    arrays = {
        "features": r["features"],
        "first_sample": r["first_sample"],
        "frame_numbers": r["frame_numbers"],
        "compute_us": r["compute_us"],
        "lag_s": r["lag_s"],
    }
    return data, arrays


def make_labels(first_sample: np.ndarray, clips: list[tuple[int, str]]) -> tuple[np.ndarray, np.ndarray]:
    clip_index = np.minimum(first_sample // FS, len(clips) - 1).astype(np.int32)
    clip_ids = np.array([clips[i][0] for i in clip_index], dtype=np.int32)
    labels = np.array([clips[i][1] for i in clip_index])
    return clip_ids, labels


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ports", nargs="+", default=["COM7", "COM8"])
    args = ap.parse_args()
    payload, clips = make_payload()
    Path("mission4_team18_all144_i8_s1_payload.bin").write_bytes(payload)

    evidence = {"full": [], "skip": [], "speed_sweep": [], "dataset": [], "flash": []}

    # Required full dataset stream on both interfaces.
    for port in args.ports:
        result, arrays = summarize_stream(port, "full_speed1", payload, 1.0)
        evidence["full"].append(result)
        clip_ids, labels = make_labels(arrays["first_sample"], clips)
        np.savez(f"mission4_{port.lower()}_dataset.npz", features=arrays["features"],
                 label=labels, clip_id=clip_ids, first_sample=arrays["first_sample"],
                 frame_numbers=arrays["frame_numbers"], compute_us=arrays["compute_us"],
                 lag_s=arrays["lag_s"])
        evidence["dataset"].append({"port": port, "frames": len(labels),
                                     "frames_per_class": {lab: int(np.sum(labels == lab)) for lab in sorted(set(labels))},
                                     "boundary_policy": "label by frame start sample"})

    # Required deliberate packet skip on COM7.
    result, arrays = summarize_stream(args.ports[0], "skip_10_11_200", payload, 1.0, (10, 11, 200))
    result["injected_packet_sequences"] = [10, 11, 200]
    result["confirmed_board_sequence_gaps"] = result["board"].get("seq_gaps")
    result["observed_first_samples_head_tail"] = {
        "head": arrays["first_sample"][:8].tolist(),
        "around_gap": arrays["first_sample"][8:16].tolist(),
        "tail": arrays["first_sample"][-8:].tolist(),
    }
    evidence["skip"].append(result)

    # Required COM speed sweep; the stream remains feature-on and store=none.
    for speed in (1.0, 2.0, 4.0, 8.0, 16.0):
        result, _arrays = summarize_stream("COM7", f"speed_{speed:g}", payload, speed)
        evidence["speed_sweep"].append(result)

    # Read-only persistence regression check on both ports.
    for port in args.ports:
        b = Board(port, baud=921600, timeout=15.0)
        try:
            evidence["flash"].append({"port": port, "info": b.info(), "crc_flash": b.crc("flash")})
        finally:
            b.close()

    Path("mission4_results.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    print(json.dumps(evidence, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
