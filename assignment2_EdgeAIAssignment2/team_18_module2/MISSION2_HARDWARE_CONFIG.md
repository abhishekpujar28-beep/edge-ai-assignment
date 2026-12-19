# Mission 2 Hardware Configuration Instructions

Use the uploaded starter sketch as the base. Do not modify firmware for PSRAM until the settings below are applied and verified with `INFO`.

## Arduino IDE

1. Board: `ESP32S3 Dev Module`.
2. USB CDC On Boot: `Enabled`.
3. Flash Size: select `16MB` (the current board reports `flash_chip=16777216`).
4. PSRAM: select `OPI PSRAM`. The verified board now reports 8,388,608 bytes of PSRAM.
5. Partition Scheme: the selected `No OTA (1MB APP/3MB SPIFFS)` reports `fs_total=3,014,656`. This is enough by raw size for the recommended int8 stream (2,304,000 bytes), but not enough for all int16 clips (4,608,000 bytes). If choosing int16, create/select a custom 16 MB partition table with a data partition larger than 4,608,000 bytes plus headroom, then verify the actual `fs_total` after upload. Do not guess capacity from the menu label.
6. Keep CPU frequency and other options at their normal/default values unless the selected ESP32 core requires a documented N16R8 setting. Record the exact menu values in the submission.

## Verification after upload

Run:

```powershell
..\.venv\Scripts\python.exe board_link.py --port COM8 info
..\.venv\Scripts\python.exe board_link.py --port COM7 info
```

Expected checks are not invented measurements: `psram_size` should become nonzero and `fs_total` must be large enough for the chosen recording format. Record the actual values. If PSRAM remains zero, stop and inspect the board variant, PSRAM menu, flash mode, and upload target before Mission 2 storage tests.

## Storage sizing

### Custom partition guidance if int16 is selected

The current 3 MB data partition is too small for 4.608 MB of raw int16 audio. Use a partition CSV/custom partition-table workflow supported by the installed ESP32 core, keep the application partition large enough for the sketch, allocate a data partition larger than 4.608 MB with headroom, select it in Arduino IDE, upload, and verify `fs_total` with `INFO`. Use the installed core's partition-table examples or generated menu output for exact offsets; do not hand-enter guessed offsets.

At 16 kHz for one second, raw sizes are: f32 64,000 bytes, int16 32,000 bytes, int8 16,000 bytes. All 144 clips therefore require 9,216,000 bytes f32, 4,608,000 bytes int16, or 2,304,000 bytes int8 before filesystem overhead. The chosen format and scale must be decided from Mission 2 measurements; do not claim that all clips fit until `INFO`, `SAVE`, power-cycle, `DUMP`, and CRC checks prove it.
