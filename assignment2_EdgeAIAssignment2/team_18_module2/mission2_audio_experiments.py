"""Mission 2 Team 18 sampling, aliasing, quantisation and SQNR experiments."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from team_audio import get_clip


def quantise(x: np.ndarray, bits: int, scale: float) -> np.ndarray:
    top = 2 ** (bits - 1) - 1
    q = np.clip(np.rint(x / scale * top), -2 ** (bits - 1), top)
    return q.astype(np.int16 if bits == 16 else np.int8)


def dequantise(q: np.ndarray, bits: int, scale: float) -> np.ndarray:
    top = 2 ** (bits - 1) - 1
    return q.astype(np.float64) * scale / top


def pack(q: np.ndarray, bits: int) -> bytes:
    """Pack already-quantised samples in the README's little-endian format."""
    return np.asarray(q, dtype="<i2" if bits == 16 else "i1").tobytes()


def unpack(data: bytes, bits: int) -> np.ndarray:
    """Unpack int16/int8 sample bytes without changing sample values."""
    return np.frombuffer(data, dtype="<i2" if bits == 16 else "i1").copy()


def sqnr(x: np.ndarray, xhat: np.ndarray) -> float:
    signal = np.mean(np.square(x.astype(np.float64)))
    error = np.mean(np.square(x.astype(np.float64) - xhat))
    return float(10 * np.log10(signal / error)) if error else float("inf")


def spectrum(x: np.ndarray, fs: int) -> tuple[np.ndarray, np.ndarray]:
    w = np.hanning(len(x))
    mag = np.abs(np.fft.rfft(x * w))
    return np.fft.rfftfreq(len(x), 1 / fs), 20 * np.log10(np.maximum(mag, 1e-12))


def main() -> int:
    silence48 = get_clip(18, 120, fs=48000, antialias=False)
    silence8_raw = get_clip(18, 120, fs=8000, antialias=False)
    silence8_filtered = get_clip(18, 120, fs=8000, antialias=True)
    word = get_clip(18, 0, fs=16000, antialias=True)
    silence16 = get_clip(18, 120, fs=16000, antialias=True)

    f48, d48 = spectrum(silence48, 48000)
    f8, d8 = spectrum(silence8_raw, 8000)
    f8f, d8f = spectrum(silence8_filtered, 8000)
    src_peak = float(f48[1 + np.argmax(d48[1:])])
    alias_pred = abs(((src_peak + 4000) % 8000) - 4000)
    raw_peak = float(f8[1 + np.argmax(d8[1:])])
    filtered_peak = float(f8f[1 + np.argmax(d8f[1:])])

    quant_rows = []
    for name, x in (("word_on", word), ("silence", silence16)):
        for bits, scales in ((16, (1.0,)), (8, (1.0, 0.5, 0.25))):
            for scale in scales:
                q = quantise(x, bits, scale)
                xhat = dequantise(q, bits, scale)
                quant_rows.append({
                    "clip": name, "bits": bits, "scale": scale,
                    "peak": float(np.max(np.abs(x))),
                    "clipped_samples": int(np.sum(np.abs(x) > scale)),
                    "sqnr_db": sqnr(x, xhat),
                    "rmse": float(np.sqrt(np.mean(np.square(x.astype(np.float64) - xhat)))),
                })

    fig, ax = plt.subplots(1, 3, figsize=(14, 4))
    ax[0].plot(f48, d48, label="48 kHz no filter")
    ax[0].set_xlim(0, 12000); ax[0].set_xlabel("Hz"); ax[0].set_ylabel("relative dB")
    ax[0].legend(); ax[0].grid(alpha=0.3)
    ax[1].plot(f8, d8, label="8 kHz no filter")
    ax[1].plot(f8f, d8f, label="8 kHz anti-alias")
    ax[1].set_xlabel("Hz"); ax[1].set_ylabel("relative dB"); ax[1].legend(); ax[1].grid(alpha=0.3)
    ax[2].bar(["i16 S=1", "i8 S=1", "i8 S=.5", "i8 S=.25"],
              [next(r["sqnr_db"] for r in quant_rows if r["clip"] == "word_on" and r["bits"] == 16 and r["scale"] == 1),
               *[next(r["sqnr_db"] for r in quant_rows if r["clip"] == "word_on" and r["bits"] == 8 and r["scale"] == s) for s in (1.0, 0.5, 0.25)]])
    ax[2].set_ylabel("word SQNR (dB)"); ax[2].tick_params(axis="x", rotation=25); ax[2].grid(axis="y", alpha=0.3)
    fig.tight_layout(); fig.savefig("mission2_audio_experiments.png", dpi=160)

    out = {
        "team": 18,
        "source_peak_hz_48k": src_peak,
        "predicted_alias_hz_at_8k": alias_pred,
        "measured_peak_hz_8k_no_filter": raw_peak,
        "measured_peak_hz_8k_antialias": filtered_peak,
        "quantisation": quant_rows,
    }
    Path("mission2_audio_results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
    print("Wrote mission2_audio_experiments.png and mission2_audio_results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
