# Mission 3 Checklist — Team 18

## Stage 3A — NumPy reference

- [x] Student implements `frame_signal`.
- [x] Student implements Hann windowing with `np.hanning`.
- [x] Student implements zero-padded `rfft` and `abs(X)**2/nfft`.
- [x] Student implements the README HTK mel filter bank.
- [x] Student implements the `1e-10` log floor.
- [x] Student implements optional orthonormal DCT-II.
- [x] Run [mission3_reference_checks.py](./mission3_reference_checks.py) successfully.
- [x] Verify the reference uses reconstructed int8 samples `q/127`, not original float32 samples.
- [x] Generate labelled plots for `on`, `off`, `stop`, `go`, `_unknown`, `_silence`.
- [x] Compare returned COM7/COM8 frames against NumPy within 0.05 dB.
- [x] Run [mission3_plot_reference.py](./mission3_plot_reference.py) after the reference checks pass.
- [x] Record the required LLM prediction about a 512-point ESP32-S3 FFT.

## Stage 3B — baseline evidence

- [x] COM7 detected and PING/INFO verified.
- [x] Identical 10-second baseline run on COM7 and COM8.
- [x] Baseline timing, lag, returned bytes and return CRC evidence saved.
- [x] COM7/COM8 comparison documented.
- [x] Timeout omissions distinguished from confirmed board-side drops.

## Optimization and validation

- [x] Student implements radix-2 FFT in `features.h`; exact target was `FeaturePipeline::dft()`.
- [x] Run [mission3_fft_validation.py](./mission3_fft_validation.py) after upload for zero, impulse, 1 kHz sine and saved Team 18 payload.
- [x] Review [MISSION3_FFT_PREPARATION.md](./MISSION3_FFT_PREPARATION.md) and record the LLM guidance in the mission log.
- [x] Compile and upload optimized firmware.
- [x] Confirm every output remains within 0.05 dB of NumPy.
- [x] Repeat COM7 and COM8 10-second tests.
- [x] Compare before/after `compute_us`, `lag_s`, feature throughput and board counters.
- [x] Test 25 ms / 10 ms and 13-MFCC configurations.
- [x] Verify Mission 2 flash CRC remains unchanged.
