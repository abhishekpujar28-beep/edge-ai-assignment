# Mission 3 Stage 3A Guide — Team 18

## Fixed parameters from README

Start with `fs=16000`, `win=480` samples (30 ms), `hop=320` samples (20 ms), `nfft=512`, `mels=40`, and `mfcc=0`. Whole frames only. For a 10-second signal at 16 kHz:

`N = 160000`; expected frames = `1 + floor((N - 480) / 320) = 499`.

The board receives int8 values and reconstructs each sample as `q / 127 * S`; with this project's `S=1.0`, NumPy must use the same reconstructed `q / 127`, not the original float32 clip.

## Required reference implementation logic

Implement this yourself in a student-owned module, following the README:

```text
for k = 0 .. 1 + floor((N-win)/hop)-1:
    frame = x[k*hop : k*hop + win]
    frame = frame * np.hanning(win)
    zero-pad frame to nfft
    X = np.fft.rfft(frame, n=nfft)
    P = abs(X)**2 / nfft
    construct mels triangular filters with mel edges 20 Hz .. fs/2
    band[m] = sum(filter[m] * P)
    logmel[m] = 10*log10(max(band[m], 1e-10))
    if mfcc > 0: apply orthonormal DCT-II and retain first mfcc values
```

Do not silently substitute `np.hamming`, `rfft` power divided by `nfft**2`, a different mel formula, a different frequency floor, or a different DCT normalization. Those changes will make board comparison fail.

## Validation checks to run after implementation

- Constant zero input: every log-mel value should be exactly the log-floor result after the filter sums reach zero.
- A short signal shorter than `win`: output shape must be `(0, mels)`.
- 160,000 reconstructed int8 samples: output shape must be `(499, 40)`.
- Confirm first-frame sample range is 0..479 and last frame starts at 159,360.
- Compare the generated 40-value vector against a hand-checked single-frame calculation before plotting all clips.
- Generate one labelled plot for `on`, `off`, `stop`, `go`, `_unknown`, and `_silence` using the first Team 18 clip of each class.

## LLM log requirement

Before Mission 3, ask an LLM: “How long does a 512-point FFT take on an ESP32-S3?” Record the exact prompt, answer, date, and the fact that it is only a prediction. Measure `compute_us` on the board; do not replace it with the prediction.

## Stage 3B baseline

The untouched starter uses a textbook DFT in `features.h`: one `cosf` and one `sinf` per frequency-bin/sample contribution, followed by the precomputed mel bank and optional DCT. Baseline outputs are collected by `mission3_baseline.py`. Optimization is deliberately not included in that harness.

The identical COM7 and COM8 10-second baselines each returned 16 of 499 expected feature frames before the host timeout, with zero return-path CRC errors. Their 16 returned feature arrays were numerically identical. See [MISSION3_RESULTS.md](./MISSION3_RESULTS.md) for the actual timing and lag measurements and the distinction between timeout omissions and confirmed board-side drops.
