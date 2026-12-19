# Assignment 2 Project Status

Updated: 2026-11-27

## Current gate

Mission 1 hardware communication and throughput work is complete enough to proceed; its f32 speed-0 saturation anomaly is documented as unresolved at byte-level. Mission 2 is complete with post-power-cycle CRC evidence. No simulated board results are recorded.

Required identification still missing from the user:

- Team number: **18** (TEAM ZORO, confirmed by the user).
- Board: the official README and starter identify `ESP32-S3-DevKitC-1 N16R8`; confirm that this is the physical board.
- Serial ports: current scan found only Bluetooth COM3 and COM4, not the ESP32 USB/native or USB-UART ports.

## Inventory and reusable implementation

- `README.md`: primary requirements, five missions, wire format, feature recipe, submission list, and troubleshooting table.
- `TEAMS.csv`: team roster and team-number mapping.
- `team_audio.py`: do not edit. It deterministically creates 144 one-second clips: 24 each of `on`, `off`, `stop`, `go`, `_unknown`, and `_silence`.
- `speech_pool.npz`: 780 source recordings. Keys are `audio`, `start`, `length`, `word`, `voice`, and scalar `sr`; audio is int16. `team_audio.py` selects command/non-command recordings using a team-seeded permutation, adds deterministic room noise/hum/regulator whine, and optionally applies a 255-tap anti-alias filter before decimation.
- `board_link.py`: reusable PySerial transport, framing/CRC, stream sender, feature-frame reader, summary parsing, `info`, `save`, `dump`, and `crc` commands. It needs extension only where later experiments require it.
- `doorbell_board_starter.ino`: reusable binary receiver, sequence/CRC counters, SRAM/PSRAM allocation, feature streaming, and LittleFS integration. `cmdSave()` is intentionally TODO for Mission 2.
- `features.h`: reusable reference feature pipeline matching the README recipe, but intentionally slow DFT implementation for Mission 3 optimization.

## Mission-wise requirements and acceptance evidence

### Mission 1 — pipe/data rate and type

Requirements: predict bytes/s for 16 kHz float32/int16/int8 and UART capacity at 115200 baud; measure `speed=0` on COM at 115200, 921600, 2000000 and on USB; plot speed versus baud and explain USB-UART versus native USB; complete real-time feasibility for 16 kHz f32/i16/i8 and 8 kHz i16/i8; measure `samples_per_packet` 8/64/320/1024 including 13-byte header/CRC; calculate board feature return bytes/s.

Acceptance evidence: prediction with arithmetic, raw measurements per port/baud/packet size, plots, real-time table, explanation, and LLM log entry. Gate: smoke test first.

### Mission 2 — sampling, quantisation, storage

Requirements: implement NumPy `quantise`, `pack`, `unpack` for int16/int8 and scale S; compare spectra at 48/8 kHz without filtering, identify alias frequency; repeat 8 kHz with anti-aliasing; measure SQNR for word/silence and smaller int8 S; choose rate/format/scale; find SRAM and PSRAM recording limits; finish `cmdSave()` using LittleFS; fit all 144 clips in flash using `fs_total` and Tools settings; unplug/replug and compare flash dump CRC with transmitted data.

Acceptance evidence: plots, SQNR table, justified settings, capacity measurements, completed firmware, Tools settings, power-cycle dump/CRC evidence, and explanation of PSRAM survival.

### Mission 3 — board features and compute speed

Requirements: implement NumPy `features(x, fs, win, hop, nfft, mels, mfcc)` exactly as the README recipe; plot one log-mel result per class; stream 10 s at real time with features and compare `compute_us`/`lag_s` on USB and COM; optimize `features.h` to within 0.05 dB of NumPy and record before/after timing; find fastest speed with features off/on and identify pipe/compute bottleneck; test 25 ms/10 ms and 13 MFCC settings, including returned bytes/s.

Acceptance evidence: matching implementation, plots, timing tables, lag/bottleneck analysis, optimized header, numerical error check, and LLM FFT-time log.

### Mission 4 — integrity, loss accounting, dataset

Requirements: predict packets/samples/features for 144 clips; stream all clips at speed 1 and check packet/sample/feature/CRC/sequence counts; repeat with skipped packets `(10, 11, 200)` and explain `first_sample`; ensure loss cannot shift labels; raise COM speed to find fastest zero-loss setting on each port; label by `first_sample` and `clip_list`; decide treatment of cross-clip frames; save features, label, clip id, and `first_sample`; write a half-page data card.

Acceptance evidence: predictions, raw summaries, exact skip experiment, zero-loss limits, label logic, dataset file, and data card.

### Mission 5 — laptop versus board/domain shift

Requirements: compare original filtered 16 kHz float32 laptop features with board features frame by frame; report mean/worst dB difference per band/class; isolate quantisation by comparing board to NumPy on identical quantised samples; repeat int8 S=1, smaller int8 S, and 8 kHz unfiltered cases with heat maps; train/test nearest-centroid using per-clip mean/std, two-thirds train and one-third test, on laptop and board features for each setting; choose and defend shipped settings.

Acceptance evidence: comparison statistics, heat maps, classifier accuracies, setting table, and defensible deployment choice.

## Setup state

- Python: `.venv`, Python 3.10.0.
- Installed required packages: NumPy 2.2.6, PySerial 3.5, Matplotlib 3.10.9. Additional useful packages already present: SciPy, librosa, scikit-learn, soundfile. No installation was needed.
- Official Arduino requirement: Arduino IDE; Espressif `esp32` board package 3.x.
- Initial Tools setting: Board `ESP32S3 Dev Module`; `USB CDC On Boot = Enabled`; leave other settings unchanged initially.
- Hardware target from template: ESP32-S3-DevKitC-1 N16R8. The N16R8/PSRAM, flash size, OPI mode, and partition setting must be verified in Arduino Tools and on the board with `INFO`; they must not be guessed.
- Latest port scan: COM3/COM4 remain Bluetooth links; COM8 is `USB Serial Device`, VID:PID `303A:1001`, serial `94:A9:90:D2:E9:24`, and is the ESP32 candidate. COM8 opens at 921600 but gives no `PONG`; the starter sketch is not yet confirmed running/responding. No successful smoke test yet.

## Completed tasks

- Read `README.md` completely.
- Recursively inventoried all workspace files outside the virtual environment.
- Inspected `TEAMS.csv`, `team_audio.py`, `speech_pool.npz`, `board_link.py`, the sketch, and `features.h`.
- Determined the 144-clip generation path and source-pool structure.
- Configured the existing Python environment and checked package availability.
- Scanned serial ports with PySerial.
- Generated `team_18_preview.wav` using the official generator.
- Ran the first real Mission 1 COM8 experiment with `feat=False`, `store=none`, `speed=0`; raw results are in `mission1_com8_results.json`.
- Created this status document and `TROUBLESHOOTING_LOG.md`.

## Pending tasks

1. User confirms physical board model.
2. Connect both board USB-C ports using known data cables; rescan ports.
3. Upload the unmodified starter sketch with the official initial Tools settings.
4. Run `python board_link.py ports`, then `python board_link.py --port <PORT> info` on each ESP32 port.
5. Run a smoke test on both ports. Only after success begin Mission 1.
6. Listen to `team_18_preview.wav` and confirm the audio is usable.
7. Implement and measure Missions 1–5, preserving the supplied template and recording real evidence.
8. Implement `cmdSave()` only when Mission 2 is reached; optimize `features.h` only when Mission 3 is reached.
9. Assemble `team_18_module2/` submission folder and required PDF/data/code artifacts.

### Mission 1 initial measurements (COM8 only)

These are preliminary physical measurements, not complete acceptance evidence. At 16 kHz for a one-second team-18 clip, effective payload throughput was approximately 499 kB/s for f32, 474 kB/s for i16, and 419 kB/s for i8. The f32 run reported board-side `bad_crc=7` and `seq_gaps=20`; i16 and i8 reported zero CRCs/gaps and 16,000 samples. This must be repeated and explained.

For i16 at 16 kHz, increasing samples per packet gave approximately 149 kB/s at 8 samples, 371 kB/s at 64, 478 kB/s at 320, and 523 kB/s at 1024, all with zero board-side loss in this run. The second board USB-C interface still needs to be connected and measured separately.

### Mission 1 two-interface measurements

- COM7 is the UART bridge: `USB-Enhanced-SERIAL CH343`, VID:PID `1A86:55D3`.
- COM8 is native USB: `USB Serial Device`, VID:PID `303A:1001`.
- Both ports passed `PING` and `INFO` before and after testing.
- Theoretical audio payload rates at 16 kHz are f32=64,000 B/s, i16=32,000 B/s, and i8=16,000 B/s. At 8 kHz, i16=16,000 B/s and i8=8,000 B/s. A 115,200-baud UART carries approximately 11,520 raw B/s before framing.
- COM7 i16 payload throughput at speed 0 was approximately 11.36 kB/s at 115,200 baud, 90.55 kB/s at 921,600, and 192.51 kB/s at 2,000,000. The four packet sizes 8/64/320/1024 gave approximately 50.5/84.1/90.4/92.1 kB/s.
- COM8 i16 payload throughput was approximately 556/489/558 kB/s in the 115,200/921,600/2,000,000 baud tests, showing that the native USB link is effectively baud-independent. Its packet-size results for 8/64/320/1024 were approximately 145/430/563/580 kB/s.
- COM7 and COM8 returned no board-side CRC/sequence errors for the i16 baud and packet sweeps. The f32 tests showed loss on both runs and need a focused repeat/explanation.
- For the default 40-value feature frame at 16 kHz, win=480 and hop=320 produce about 50 frames/s. Each returned frame is 8+40*4 payload bytes plus the 13-byte wire overhead = 181 B, or about 9,050 B/s on the wire. With 13 MFCC values this is 73 B/frame, or about 3,650 B/s.
- Remaining Mission 1 evidence: plot throughput versus baud, repeat/diagnose f32 loss, measure real-time (`speed=1`) feasibility explicitly, and include the LLM log/prediction.
- Completed the real-time checks on COM7 and COM8 for 16 kHz f32/i16/i8 and 8 kHz i16/i8. Every test completed approximately one second of audio with zero board-side CRC errors, sequence gaps, or missing samples. Results are in `mission1_com7_realtime.json` and `mission1_com8_realtime.json`.
- Generated `mission1_throughput.png` from the saved baud and packet measurements.
- Mission 1 still needs a focused repeat/diagnosis of the f32 `speed=0` anomaly and the required LLM log entry before it can be marked complete.
- Focused f32 diagnosis completed and documented in `MISSION1_RESULTS.md`; `mission1_f32_diagnosis_com8.json` and `mission1_f32_diagnosis.png` preserve the repeat evidence. The likely cause is receiver-side saturation under unpaced transmission; the exact byte-level overflow mechanism is unresolved because the starter exposes no dedicated RX-buffer overflow counter.
- Prepared `MISSION2_HARDWARE_CONFIG.md`. The verified board now has OPI PSRAM enabled; the current 3,014,656-byte filesystem is sufficient for raw int8 storage but not raw int16 storage for all 144 clips.
- User supplied verified Mission 2 configuration: OPI PSRAM enabled, PSRAM 8,388,608 bytes, flash 16,777,216 bytes, filesystem 3,014,656 bytes, partition `No OTA (1MB APP/3MB SPIFFS)`, COM8. Audio experiments, all-clip scale statistics, and SRAM/PSRAM allocation tests are recorded in `MISSION2_RESULTS.md` and the `mission2_*` JSON/PNG files.
- `cmdSave()` has been implemented but is not physically uploaded or persistence-verified yet. Required next action: upload the modified sketch, run a stored-stream SAVE/dump/CRC power-cycle test, and only then mark persistent storage complete.
- Pre-power-cycle persistence passed on COM8: 2,304,000 int8 samples/bytes, 2,250 data packets, zero CRC/gap/store-full errors; `SAVE` and immediate flash CRC both reported 2,304,000 bytes and CRC `b24c1e73`.
- Post-power-cycle persistence passed: `CRC psram n=0`; flash dump was exactly 2,304,000 bytes, CRC `b24c1e73`, and byte-for-byte identical to the laptop payload. Mission 2 is complete; see `MISSION2_CHECKLIST.md` and `mission2_post_powercycle_results.json`.

### Mission 3 Stage 3A/3B current status

- README parameters recorded: `fs=16000`, `win=480`, `hop=320`, `nfft=512`, `mels=40`, `mfcc=0`, Hann window, power `abs(X)^2/nfft`, mel edges 20 Hz to 8 kHz, log floor `1e-10`, whole frames only.
- The board receives Team 18 int8 `S=1.0` samples and reconstructs `q/127`; the NumPy comparison must use those reconstructed values.
- Existing `features.h` supports feature streaming and was inspected but not optimized. It uses a textbook DFT and is intentionally preserved for the baseline.
- COM8 baseline completed with actual evidence: expected 499 frames, received 16, 483 missing, return CRC errors 0, `compute_us` 1,855,704–1,903,029, and `lag_s` grew from 1.9286723 to 29.5181837 seconds. The board summary timed out before returning and is not claimed.
- COM7 baseline is pending because the USB-UART interface was physically disconnected during the run.
- Stage 3A student NumPy implementation, six labelled plots, and board-versus-NumPy numerical differences remain pending. No finished restricted implementation was inserted.
- Evidence and interpretation are in [MISSION3_RESULTS.md](./MISSION3_RESULTS.md), [MISSION3_GUIDE.md](./MISSION3_GUIDE.md), `../mission3_baseline_com8_results.json`, `../mission3_baseline_com8_features.npz`, and `../mission3_10s_team18_i8_s1_payload.bin`.
- Added the restricted implementation scaffold [mission3_reference_template.py](./mission3_reference_template.py), validation runner [mission3_reference_checks.py](./mission3_reference_checks.py), and [MISSION3_CHECKLIST.md](./MISSION3_CHECKLIST.md). These contain no finished feature or FFT implementation.
- FFT optimization remains pending student implementation or an explicitly permitted library adaptation. The existing firmware was not modified after the baseline.
- Preserved the exact baseline as [features_baseline_mission3_stage3c.h](./doorbell_board_starter/features_baseline_mission3_stage3c.h). The restricted replacement target is `FeaturePipeline::dft()` in [features.h](./doorbell_board_starter/features.h); no optimized firmware is ready for upload yet.
- Added [mission3_fft_validation.py](./mission3_fft_validation.py), a syntax-checked post-upload harness for zero, impulse, 1 kHz sine and the saved Team 18 payload. It reports frame counts, board counters, timing, lag, CRCs and NumPy error without implementing the restricted FFT.
- Reviewed the student FFT changes against the preserved baseline: only twiddle allocation/initialization/freeing and `dft()` were changed. Python reference checks and the saved COM7/COM8 numerical comparison pass. No Arduino/native C++ compiler is available here, so compile compatibility remains an Arduino IDE check.
- Confirmed all seven Stage 3A functions still contain `NotImplementedError`; this is the expected restricted-work boundary. Added [mission3_plot_reference.py](./mission3_plot_reference.py) for the six plots after the student's reference passes and [MISSION3_FFT_PREPARATION.md](./MISSION3_FFT_PREPARATION.md) for the non-code radix-2 plan.
- Student completed all seven NumPy reference functions. Validation passed; six Team 18 plots were generated under [mission3_plots_team18](./mission3_plots_team18). Saved COM7/COM8 board-versus-NumPy comparison passed 0.05 dB: maximum absolute difference 0.0006741 dB on the returned frames. The comparison explicitly uses `q.astype(np.float32) / 127.0` once.
- Optimized firmware uploaded and validated on COM7 and COM8. Default 10-second run returned 499/499 features on both ports, zero board CRCs, zero sequence gaps, zero UART errors, mean compute 1,624.44 µs (COM7) and 1,619.58 µs (COM8), and maximum NumPy error 0.0000786 dB. Speedup versus baseline was 1,143.87x and 1,149.03x respectively.
- Alternate 25 ms/10 ms and 13-MFCC runs passed on both ports with full counts, zero loss, and maximum errors 0.0000825 dB and 0.0000831 dB. Flash CRC regression remained `b24c1e73` with 2,304,000 bytes on both ports.
- Mission 3 is complete. Mission 4 has been prepared in [MISSION4_GUIDE.md](./MISSION4_GUIDE.md). Physical action required: keep both COM7 and COM8 connected and run the all-144 stream, deliberate skip test, and COM7 speed sweep; do not overwrite the verified Mission 2 flash recording.

### Mission 4 current status

- Full Team 18 streaming is complete on COM7 and COM8 with `store=none`: 7,200 packets, 2,304,000 samples and 7,199/7,199 feature frames on each port; zero CRC, sequence-gap and UART errors.
- Deliberate skip `(10, 11, 200)` is complete. The board detected exactly three sequence gaps and returned 2,303,040 samples and 7,196 features. The post-gap `first_sample` shift is preserved as evidence.
- COM7 speed sweep is complete through speed 512. Every tested speed was loss-free; speed 8 and above were compute-limited near 26 seconds for the 144-second payload. No failure threshold was observed.
- Mission 2 flash was checked read-only after Mission 4: 2,304,000 bytes, CRC `b24c1e73`; no `SAVE` command was issued.
- Results, checklist, data card, datasets and raw JSON evidence are in [MISSION4_RESULTS.md](./MISSION4_RESULTS.md), [MISSION4_CHECKLIST.md](./MISSION4_CHECKLIST.md), [data_card.md](./data_card.md), [mission4_results.json](./mission4_results.json), [mission4_speed_followup.json](./mission4_speed_followup.json), [mission4_speed_high.json](./mission4_speed_high.json), [mission4_com7_dataset.npz](./mission4_com7_dataset.npz) and [mission4_com8_dataset.npz](./mission4_com8_dataset.npz).
- Mission 5 is prepared in [MISSION5_GUIDE.md](./MISSION5_GUIDE.md). The remaining assignment-level item is student review and ownership of the loss-safe labelling implementation and final PDF/reflection.

### Mission 5 current status

- Laptop features were generated from original Team 18 float32 clips and reconstructed int8 clips using the validated Mission 3 reference. Continuous frames were aligned by `first_sample`; no unmatched frames were found.
- COM7/COM8 versus same int8 S=1 laptop features passed the 0.05 dB requirement with maximum difference 0.000139 dB. Versus original float32 features, maximum difference was 21.071355 dB and mean difference 2.010955 dB, isolating quantisation as the dominant difference.
- COM7 and COM8 alternate settings passed at speed 1: int8 S=0.5/16 kHz produced 7,199/7,199 features; int8/8 kHz without anti-aliasing produced 3,599/3,599 on both ports. Earlier faster runs are preserved as actual CRC/gap/timeout failures.
- Nearest-centroid evaluation used 96 train and 48 test clips, 16/8 per class, seed `20261128`, training-only standardisation and no frame leakage. Baseline laptop accuracy was 79.17% for int8 S=1; COM7 and COM8 board accuracy was also 79.17%.
- Mission 5 evidence is in [MISSION5_RESULTS.md](./MISSION5_RESULTS.md), [MISSION5_CHECKLIST.md](./MISSION5_CHECKLIST.md), [mission5_results.json](./mission5_results.json), [mission5_laptop_features.npz](./mission5_laptop_features.npz), [mission5_comparison_summary.csv](./mission5_comparison_summary.csv), [mission5_classifier_summary.csv](./mission5_classifier_summary.csv) and the generated heatmaps/confusion plots.
- Final submission gaps are recorded in [FINAL_ASSIGNMENT_AUDIT.md](./FINAL_ASSIGNMENT_AUDIT.md): PDF, commitment memo, team reflection and final folder/ZIP.

## Hardware dependencies and upload checklist

- ESP32-S3-DevKitC-1 N16R8 with both USB-C ports available.
- Two USB data cables (one may be power-only; that is a known failure mode).
- Arduino IDE and Espressif ESP32 core 3.x.
- Initial Arduino Tools: `ESP32S3 Dev Module`, USB CDC On Boot enabled. Confirm flash size, PSRAM mode, and partition scheme from the actual board/package before Mission 2 storage tests.
- If upload says “Failed to connect”, hold BOOT while Arduino IDE says “Connecting…”, then release; press RST after upload if needed.

## Commands

From the inner assignment folder:

```powershell
..\.venv\Scripts\python.exe board_link.py ports
..\.venv\Scripts\python.exe board_link.py --port <PORT> info
..\.venv\Scripts\python.exe board_link.py --port <PORT> ping
..\.venv\Scripts\python.exe team_audio.py <TEAM_NUMBER>
```

Later commands must use the chosen port and real board settings. Do not report results until the board summary and raw output are saved.

## Known errors and fixes

- No ESP32 port currently appears: use the other USB-C socket, use a known data cable, reconnect after upload, and rescan. COM3/COM4 are Bluetooth and are not board candidates.
- Upload connection failure: hold BOOT during “Connecting…”, then release; use RST after upload.
- `info()` timeout: check the selected ESP32 port and baud (default 921600), then press RST.
- `ERR no psram`: verify the actual board variant and Arduino Tools PSRAM setting before changing firmware.
- `ERR flash full`/`no filesystem`: inspect `fs_total` from `INFO` and the selected partition scheme.
- `SAVE` currently returns `ERR SAVE not written yet`; this is intentional starter TODO and is not fixed yet.
- The repository root is not safely isolated for Git status in this workspace; avoid broad Git operations and preserve all supplied files.

## Required submission artifacts

- PDF with Mission 1–5 records, each containing Aim, Background, Prediction, Method, Observations, Analysis, What we learnt, and LLM log.
- All Python code (`.py` or `.ipynb`).
- Finished `.ino` and `features.h`, plus Arduino Tools settings.
- Dataset `.npz` or `.csv`.
- Data card, inside PDF or as `data_card.md`.
- One-page client commitment memo.
- LLM log and team reflection with roles for each mission.
- Final folder named `team_NN_module2/`, zipped as instructed.
- Live-check proof: all 144 clips, `SAVE`, unplug/replug, flash dump/CRC, loss counts, and dataset.

## Final report correction status — 2026-11-28

- Corrected report title page with the supplied four team members, course, faculty, team number and submission date.
- Regenerated `team_18_module2/team_18_module2_report.pdf` with all six Mission 3 log-Mel plots, figure captions, high-contrast table headers, DFT-versus-FFT evidence, packet/sample/frame formulas, classifier comparison, confusion-matrix discussion and boundary-safe classification results.
- Boundary-safe evaluation excluded 143 crossing frames and measured 75.00% for laptop, COM7 and COM8; the documented frame-start result of 79.17% remains preserved.
- Updated the reflection/LLM log to disclose that ChatGPT supplied complete NumPy and radix-2 FFT implementation code and Codex assisted with automation, validation, classifier implementation and documentation.
- Original report preserved outside the submission folder as `team_18_module2_report_original_backup.pdf`.
- ZIP rebuild is intentionally pending completion of personal reflections and faculty-policy confirmation; the existing ZIP must not be submitted as the corrected package.
