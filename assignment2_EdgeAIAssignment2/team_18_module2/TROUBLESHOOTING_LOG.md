# Troubleshooting Log

## 2026-11-27 — initial inspection

- Python environment configured successfully: `.venv`, Python 3.10.0.
- Required packages already available: NumPy 2.2.6, PySerial 3.5, Matplotlib 3.10.9. No package installation performed.
- PySerial scan detected COM3 and COM4, both Microsoft Bluetooth serial links. No ESP32 USB/native or USB-UART port is currently visible.
- Action required: connect both ESP32 USB-C ports with data-capable cables and rescan.
- Mission 1 remains intentionally blocked until `PING`/`INFO` succeeds against the physical board.

## 2026-11-27 — first board smoke-test attempt

- User reported COM3 and COM4 after connecting the board.
- `smoke_test.py COM3 --baud 921600` failed while opening the port with Windows semaphore timeout.
- `smoke_test.py COM4 --baud 921600` failed while opening the port with Windows access denied.
- PySerial still describes both ports as `Standard Serial over Bluetooth link`, so they have not yet been verified as ESP32 ports.
- Action required: close Arduino Serial Monitor/Serial Plotter and every other serial terminal; in Arduino IDE select Tools > Port and confirm the ESP32-specific port name. Then rerun the smoke test one port at a time.
- Retest on user-selected COM3 produced the same Windows semaphore timeout (error 121) before any command was sent.
- Retest on user-selected COM4 failed with Windows `Access is denied` before any command was sent.
- A new COM8 appeared as `USB Serial Device`, VID:PID `303A:1001`, serial `94:A9:90:D2:E9:24`; this identifies the ESP32 USB device rather than Bluetooth.
- `smoke_test.py COM8 --baud 921600` opened the port but timed out waiting for `PONG`. The starter sketch is not yet confirmed running/responding on COM8.
- After firmware upload and reset, COM8 smoke test passed: `PING=PONG`, CPU 240 MHz, flash 16 MiB, filesystem 1,441,792 bytes, PSRAM reported 0.
- First Mission 1 COM8 run completed. f32 at speed 0 showed `bad_crc=7`, `seq_gaps=20`; i16/i8 showed zero errors. Packet sizes 8/64/320/1024 samples completed with zero board-side loss. Treat f32 loss as a real result to reproduce, not as a software assumption.
- Second interface detected and verified: COM7 is the CH343 UART bridge; COM8 is native USB. Both passed smoke tests before and after the baud sweep.
- COM7 i16 speed-0 payload rates were about 11.36 kB/s at 115200, 90.55 kB/s at 921600, and 192.51 kB/s at 2000000 baud. COM8 rates were about 556/489/558 kB/s respectively, demonstrating native USB baud independence.
- The extended COM8 f32 run ended by timeout with 5 bad CRCs and only 8,320 samples; this is preserved in `mission1_com8_extended_results.json` and requires diagnosis/repetition.
- Real-time `speed=1` checks passed on COM7 and COM8 for 16 kHz f32/i16/i8 and 8 kHz i16/i8; all five cases on each interface completed one second with zero board-side CRCs, sequence gaps, and sample loss.
- Focused f32 repeat on COM8: speed 0 failed at packet sizes 64, 320, and 1024 (timeouts, 28/4/1 bad CRCs, 9,152/8,640/8,192 samples); speed 1 with packet 320 passed all 16,000 samples and zero errors. Packet size alone is not sufficient to explain the failure. Receiver saturation under unpaced transmission is the leading hypothesis; exact byte-level overflow remains unresolved because `uart_errors` stayed zero and the starter has no dedicated RX-buffer counter.
- Mission 2 audio experiment: Team 18 48 kHz whine peak 6066 Hz aliased to 1934 Hz at 8 kHz without filtering; anti-alias filtering removed it. All-clip int8 S=1 had 0 clipped samples and 30.16 dB aggregate SQNR; S=0.5 clipped 2807 samples and measured 28.42 dB aggregate SQNR.
- Mission 2 capacity experiment: SRAM 233000-byte allocation succeeded and 234000 failed; PSRAM 8257524 succeeded and 8260000 failed. These are allocation limits using tiny streams, not full-recording proof.
- Modified `cmdSave()` is present in the sketch but requires a physical upload before SAVE/power-cycle/flash CRC can be tested.
- Persistence pre-power-cycle test passed after modified firmware upload: `frames_ok=2251`, `bad_crc=0`, `seq_gaps=0`, `samples=2304000`, `stored=2304000`; `SAVE` and `CRC flash` both reported `n=2304000`, CRC `b24c1e73`. The runner initially marked the check false because it compared an integer CRC to a hex string; the saved evidence was corrected to the numerically matching result.
- Post-power-cycle readback passed on COM8: PSRAM CRC returned `n=0`; flash dump returned 2,304,000 bytes with CRC `b24c1e73`; byte-by-byte comparison against the laptop payload was exact.

## 2026-11-27 — Mission 3 COM7 comparison

- COM7 was detected as `USB-Enhanced-SERIAL CH343`; COM8 remained `USB Serial Device`. COM7 PING/INFO passed at 921600 baud.
- The unchanged 10-second baseline was repeated on COM7 with payload CRC `0706f50c`, `fs=16000`, int8 `S=1.0`, `win=480`, `hop=320`, `nfft=512`, `mels=40`, `mfcc=0`, `speed=1`, and 320 samples per packet.
- COM7 returned 16 of 499 expected feature frames, with 483 not received before the host timeout, zero return CRC errors, `compute_us` 1,855,713–1,867,707, and lag 1.8911981–29.4790847 seconds.
- COM7 and COM8 returned identical 16-frame feature arrays (maximum absolute difference 0.0). The equal result indicates board compute is the limiting factor in this baseline.
- The 483 missing values are timeout omissions, not confirmed board-side packet drops. The board summary did not arrive, so confirmed sequence-gap/UART-overflow counts remain unknown.

## 2026-11-27 — Mission 3 implementation preparation

- Added `mission3_reference_template.py` with function signatures and `NotImplementedError` placeholders only. Added `mission3_reference_checks.py` with framing, Hann, spectrum, mel, log-floor, output-shape and MFCC validation assertions.
- The checks are intentionally not claimed as passing until the student fills in the restricted functions. No NumPy feature implementation, FFT implementation, or optimized firmware was inserted.
- Added `MISSION3_CHECKLIST.md` to track Stage 3A, baseline, optimization and hardware validation separately.
- Validation failed immediately at `frame_signal()` with `NotImplementedError`. Inspection confirmed all seven restricted Stage 3A functions are still placeholders; assertions were not bypassed. Added the permitted plot helper and radix-2 preparation notes, but did not insert restricted implementations.
- Student filled all seven reference functions. `mission3_reference_checks.py` passed. Six Team 18 plots were generated. Board comparison on the saved COM7 and COM8 baseline frames used one int8 reconstruction (`q.astype(np.float32) / 127.0`) and measured maximum absolute difference 0.0006741 dB, within the 0.05 dB requirement.
- Preserved the unmodified Stage 3C baseline `features.h` as `features_baseline_mission3_stage3c.h`; both files initially matched SHA-256 `44C0719CE7E62F30577624DFB7EA06706123127D8AA123CA82D8325152CF07BA`. The exact optimization target is `FeaturePipeline::dft()`.
- Added and syntax-checked `mission3_fft_validation.py`. It is intentionally not run against the board until the student FFT implementation is uploaded; no optimized timing or numerical result is claimed.
- Reviewed updated `features.h`: twiddle arrays are allocated once in `begin()`, freed in `end()`, and indexed within bounds for power-of-two `nfft`; `compute()` and the sketch were not changed. Laptop reference checks pass. Arduino IDE compilation remains the required next verification because no local Arduino/C++ compiler is available.
- Post-upload optimized validation passed: COM7 and COM8 each returned 499/499 default frames, zero CRC errors, zero sequence gaps and zero UART errors. Mean compute was 1,624.44 µs on COM7 and 1,619.58 µs on COM8; maximum error versus NumPy was 0.0000786 dB.
- Required variants passed: 998/998 frames for 25 ms/10 ms and 499/499 for 13 MFCCs on both ports. Flash CRC remained 2,304,000 bytes and `b24c1e73` on both ports.
- Mission 4 preparation added in `MISSION4_GUIDE.md`. The next physical experiments require both USB interfaces and must use `store=none` so the verified Mission 2 flash recording is not overwritten.

## 2026-11-28 — Mission 4 experiments

- Full 144-clip stream completed on COM7 and COM8 with the optimized firmware, 16 kHz int8 `S=1.0`, 320-sample packets, features enabled and `store=none`. Both ports returned 7,200 packets, 2,304,000 samples and 7,199 features with zero CRC errors, sequence gaps, duplicates, length errors and UART errors.
- Deliberate skip `(10, 11, 200)` on COM7 produced exactly three board sequence gaps, zero CRC/UART errors, 2,303,040 samples and 7,196 features. This is deliberate packet loss, not a timeout or unexpected communication failure.
- COM7 speed sweep through 512 remained loss-free. From speed 8 upward, elapsed time plateaued near 26 seconds for the 144-second dataset while mean compute remained about 1.666 ms/frame; this identifies board feature computation as the bottleneck. No higher-speed failure was observed.
- Mission 4 did not issue `SAVE`. Read-only flash checks remained 2,304,000 bytes with CRC `b24c1e73`.
- Dataset and evidence files were written: `mission4_team18_all144_i8_s1_payload.bin`, `mission4_com7_dataset.npz`, `mission4_com8_dataset.npz`, `mission4_results.json`, `mission4_speed_followup.json`, `mission4_speed_high.json`, `MISSION4_RESULTS.md`, `MISSION4_CHECKLIST.md` and `data_card.md`.

## 2026-11-28 — Mission 5 experiments

- Laptop/board comparisons used 7,199 aligned frames at 16 kHz and 3,599 aligned frames at 8 kHz. Same reconstructed int8 samples passed the 0.05 dB tolerance: COM7/COM8 S=1 max 0.000139 dB, COM8 S=0.5 max 0.000166 dB, and COM8 8 kHz unfiltered max 0.000060 dB.
- Comparing the board with original float32 16 kHz filtered audio produced max 21.071355 dB and mean 2.010955 dB. This is retained as the measured quantisation/domain shift, not treated as an FFT failure.
- COM8 alternate runs at speed 512 and 16 were actual failures with CRCs, sequence gaps and timeouts. They were repeated at speed 1 and passed with complete feature counts and zero errors. The failure evidence is preserved in `mission5_board_alt_speed512_failed.json` and `mission5_board_alt_speed16_failed.json`.
- Nearest-centroid split used 16 train and 8 test clips per class, seed `20261128`, with standardisation fitted on training data only. Laptop int8 S=1 and both baseline board ports achieved 79.17% on the fixed 48-clip test set.
- Mission 5 results, plots, machine-readable evidence and final audit were added in `MISSION5_RESULTS.md`, `MISSION5_CHECKLIST.md`, `mission5_results.json` and `FINAL_ASSIGNMENT_AUDIT.md`.
- COM7 alternate Mission 5 runs completed at speed 1: S=0.5/16 kHz returned 7,199/7,199 features with zero errors; 8 kHz unfiltered returned 3,599/3,599 with zero errors. COM7 and COM8 alternate classifier accuracy was 72.92% for S=0.5 and 64.58% for 8 kHz unfiltered.

## 2026-11-27 — Mission 3 baseline

- Confirmed the README feature recipe: 16 kHz, 480-sample window, 320-sample hop, 512-point FFT, 40 mel bands, no MFCC, Hann window, `abs(X)^2/nfft`, 20 Hz–8 kHz mel range, and `1e-10` log floor.
- COM8 baseline used a 160,000-byte Team 18 int8 `S=1.0` payload reconstructed by the board as `q/127`. Expected 499 feature frames.
- Actual COM8 result: 16 feature frames received, 483 missing, zero return-path CRC errors. `compute_us` ranged from 1,855,704 to 1,903,029 microseconds. `lag_s` increased from 1.9286723 to 29.5181837 seconds. The host timed out before a board summary was returned, so board-side summary counters are not inferred.
- Interpretation: the untouched textbook DFT is computationally far slower than the 20 ms hop budget. This is a measured baseline, not a fabricated real-time claim. Optimization is deferred as required.
- COM7 baseline was not run because the USB-UART cable/interface was disconnected. Reconnect it before comparing COM7 and COM8.
- Post-baseline COM8 smoke test passed, confirming the board remains responsive.

## Known starter TODO

- `doorbell_board_starter.ino` contains an intentional `cmdSave()` TODO. It currently returns `ERR SAVE not written yet`; implement only for Mission 2 after board communication is established.

## Procedure for future entries

For every failure, record date/time, port, baud, Arduino Tools settings, exact command, exact error/output, physical action, fix, and whether the result was reproduced. Never replace a failed hardware result with a simulation.
