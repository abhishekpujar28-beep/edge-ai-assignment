# Mission 3 Results — Team 18

## Scope and restrictions

This record covers the Stage 3A reference requirements and the Stage 3B baseline using the untouched feature implementation. `features.h` was not optimized and no finished NumPy feature implementation was inserted, because the README says the student must write that code and the LLM may provide explanations, checks and hints only.

## Required feature recipe

- Sampling rate: 16,000 Hz
- Window: 480 samples (30 ms)
- Hop: 320 samples (20 ms)
- FFT size: 512
- Mel bands: 40
- MFCC count: 0
- Window: `np.hanning(480)`
- Spectrum: zero-padded real FFT, `abs(X)**2 / nfft`
- Mel range: 20 Hz to 8,000 Hz, equally spaced in `2595*log10(1+f/700)`
- Log floor: `max(band, 1e-10)` before `10*log10`
- Whole frames only

For 160,000 samples, the expected frame count is `1 + floor((160000-480)/320) = 499`; the final frame starts at sample 159,360.

The reference must use the board-reconstructed samples, `xhat = q/127` for Team 18's int8, `S=1.0` stream. It must not use the original float32 samples for the same-quantisation comparison.

## Stage 3A status

The AI-assisted NumPy implementation in [mission3_reference_template.py](./mission3_reference_template.py) passed all checks in [mission3_reference_checks.py](./mission3_reference_checks.py). The six labelled plots were generated in [mission3_plots_team18](./mission3_plots_team18).

The implementation was checked against the README and [features.h](./doorbell_board_starter/features.h): Hann window, rFFT power normalization, HTK mel spacing from 20 Hz to `fs/2`, `1e-10` log floor, and orthonormal DCT-II. The plotting and comparison callers reconstruct the board input exactly as `q.astype(np.float32) / 127.0`; no second scale factor is applied.

Required checks are: zero input reaches the log floor, a signal shorter than 480 samples returns shape `(0, 40)`, the 10-second reconstructed payload returns `(499, 40)`, frame boundaries are verified, and one hand-checked frame is compared before plotting `on`, `off`, `stop`, `go`, `_unknown`, and `_silence`.

### LLM log entry

- Date: 2026-11-27
- Exact prompt: “How long does a 512-point FFT take on an ESP32-S3?”
- LLM answer: “There is no single guaranteed time because clock rate, implementation, floating-point/integer type, library and memory placement matter. An optimized 512-point FFT should plausibly be in the microsecond-to-low-millisecond range, while the existing textbook trigonometric DFT can be much slower. Treat this only as a prediction; measure `compute_us` on the board.”
- Use: prediction only; the measured starter baseline was approximately 1.86 seconds per frame and is the authoritative result.
- AI assistance record: ChatGPT supplied complete implementation code for the NumPy reference functions and radix-2 `dft()` changes. Codex assisted with automation, validation, comparison and documentation. These implementations must not be described as independently student-written; faculty approval or independent reimplementation may be required.

## Stage 3B baseline

The existing firmware supports feature extraction. The `feat=1` stream path is active, returns `F` frames with `first_sample`, `compute_us`, and float32 feature values, and uses the precomputed mel bank in `features.h`. Therefore no firmware update was required to perform the baseline. The current implementation uses the deliberately slow textbook DFT; it was not modified.

### COM8 native USB — actual run

Evidence files:

- [mission3_baseline_com8_results.json](../mission3_baseline_com8_results.json)
- [mission3_baseline_com8_features.npz](../mission3_baseline_com8_features.npz)
- [mission3_10s_team18_i8_s1_payload.bin](../mission3_10s_team18_i8_s1_payload.bin)
- [mission3_baseline.py](./mission3_baseline.py)

The test used the same 160,000-byte, 10-second Team 18 int8 payload for the feature baseline. The payload CRC was `0706f50c`. The input clip IDs were `0,24,48,72,96,120,1,25,49,73`, one second each, and the board was configured for `fs=16000`, `win=480`, `hop=320`, `nfft=512`, `mels=40`, `mfcc=0`, `speed=1`, `samples_per_packet=320`, `store=none`.

Observed values:

- Expected feature frames: 499
- Actual received feature frames: 16
- Missing feature frames: 483
- Return-path CRC errors: 0
- `compute_us`: 1,855,704 to 1,903,029 microseconds per returned frame
- `lag_s`: 1.9286723 s for the first returned frame, increasing to 29.5181837 s for the sixteenth
- Received feature wire bytes: 2,896 total, or 289.6 bytes per audio second for the 16 returned frames
- Board summary: not returned before the host-side timeout; therefore board-side `frames_ok`, `max_us`, `avg_us` and UART counters are not claimed here

The increasing lag and approximately 1.86-second compute time per frame are direct evidence that the baseline DFT cannot keep up with a 20 ms hop. The zero return CRC count means the 16 received feature frames were not damaged on the return path; it does not mean that all expected frames were produced.

### COM7 USB-UART

The COM7 USB-UART baseline was completed after reconnecting the interface. Evidence files are [mission3_baseline_com7_results.json](./mission3_baseline_com7_results.json) and [mission3_baseline_com7_features.npz](./mission3_baseline_com7_features.npz). The run used the identical payload CRC `0706f50c`, clip IDs, stream settings, packet size, speed, and timeout as COM8.

Observed values:

- Expected feature frames: 499
- Actual received feature frames: 16
- Missing before host timeout: 483
- Return-path CRC errors: 0
- `compute_us`: 1,855,713 to 1,867,707 microseconds; mean 1,858,140.1 microseconds
- `lag_s`: 1.8911981 s initially, increasing to 29.4790847 s; mean 15.6942095 s
- Received feature wire bytes: 2,896 total, or 289.6 bytes per audio second for the 16 returned frames
- Board summary: not returned before the host-side timeout; board-side dropped-packet counters are therefore not claimed

## COM7 versus COM8 baseline comparison

| Measure | COM7 USB-UART | COM8 native USB |
|---|---:|---:|
| Expected frames | 499 | 499 |
| Received frames | 16 | 16 |
| Not received before timeout | 483 | 483 |
| Return CRC errors | 0 | 0 |
| `compute_us` range | 1,855,713–1,867,707 | 1,855,704–1,903,029 |
| Mean `compute_us` | 1,858,140.1 | 1,860,942.9 |
| `lag_s` range | 1.8912–29.4791 | 1.9287–29.5182 |
| Feature wire bytes received | 2,896 | 2,896 |

The two saved feature arrays have maximum absolute numerical difference 0.0 for the 16 frames that both ports returned. This supports the conclusion that board computation, not the serial interface, is the bottleneck in this baseline. “483 missing” means the host did not receive those expected feature frames before the harness timeout; it is not evidence that 483 packets were confirmed dropped. Because the board summary did not arrive, confirmed board-side feature-drop or UART-overflow counts remain unknown.

### Board-versus-NumPy difference

Measured using [mission3_reference_comparison.json](./mission3_reference_comparison.json). The saved board frames were aligned by `first_sample` to the 499-frame NumPy output.

- COM7: maximum absolute difference 0.0006741 dB, mean absolute difference 0.0000841 dB, RMSE 0.0001329 dB
- COM8: maximum absolute difference 0.0006741 dB, mean absolute difference 0.0000841 dB, RMSE 0.0001329 dB
- Both ports pass the required 0.05 dB tolerance for the 16 returned baseline frames.
- Alignment was valid for every returned frame; the full reference shape was `(499, 40)` and the saved board shape was `(16, 40)`.

## Interpretation and next action

The optimized radix-2 FFT now meets the real-time requirement. Full post-upload evidence is in [mission3_fft_validation_results.json](./mission3_fft_validation_results.json) and [mission3_variant_results.json](./mission3_variant_results.json).

### Optimized default configuration

| Port | Expected/received | Board CRC / gaps | Mean compute | Max lag | Max NumPy error | Feature bytes/s |
|---|---:|---:|---:|---:|---:|---:|
| COM7 | 499 / 499 | 0 / 0 | 1,624.44 µs | 0.04296 s | 0.0000786 dB | 9,049.0 |
| COM8 | 499 / 499 | 0 / 0 | 1,619.58 µs | 0.04148 s | 0.0000786 dB | 9,049.0 |

The optimized board summary on both ports reported `frames_ok=501`, `features=499`, `bad_crc=0`, `seq_gaps=0`, `uart_errors=0`, and `samples=160000`. The extra two frames are the 500 data packets plus the end frame; the feature count is the required 499.

Compared with the saved baseline DFT means:

- COM7: 1,858,140.06 µs to 1,624.44 µs, approximately 1,143.87x faster, 99.9126% reduction.
- COM8: 1,860,942.88 µs to 1,619.58 µs, approximately 1,149.03x faster, 99.9130% reduction.

### Required alternate configurations

- 25 ms window / 10 ms hop (`win=400`, `hop=160`, log-mel): 998/998 frames on both ports, zero loss, zero CRCs, zero sequence gaps, mean compute 1,619.18 µs on COM7 and 1,635.19 µs on COM8, maximum error 0.0000825 dB, 18,063.8 feature bytes/s.
- 13 MFCCs (`win=480`, `hop=320`, `mfcc=13`): 499/499 frames on both ports, zero loss, zero CRCs, zero sequence gaps, mean compute 1,654.64 µs on COM7 and 1,650.35 µs on COM8, maximum error 0.0000831 dB, 3,642.7 feature bytes/s.

### Mission 2 persistence regression check

Without rewriting or saving the recording, `CRC flash` returned 2,304,000 bytes and decimal CRC `2991332979` on both COM7 and COM8. This is hexadecimal `b24c1e73`, matching the preserved Mission 2 payload CRC.

Mission 3 is experimentally complete for the required configurations. Mission 4 remains to be prepared and executed.
