# Mission 2 Results — Team 18

## Sampling and aliasing

Team 18's 48 kHz silence clip has a measured regulator-whine peak at 6,066 Hz. Decimating to 8 kHz without an anti-alias filter produces a measured peak at 1,934 Hz, exactly the expected alias:

`|6066 - 8000| = 1934 Hz`.

With the supplied anti-alias filter before decimation, the 1,934 Hz peak is removed; the remaining strongest measured peak is 50 Hz mains hum. This demonstrates that filtering must happen before sampling/decimation.

## Quantisation and SQNR

Measured on a Team 18 `on` word and a Team 18 silence clip at 16 kHz with the supplied quantisation rule:

| Clip | Format/scale | SQNR | Clipped samples |
|---|---|---:|---:|
| word | int16, S=1 | 79.42 dB | 0 |
| word | int8, S=1 | 31.18 dB | 0 |
| word | int8, S=0.5 | 33.60 dB | 18 |
| word | int8, S=0.25 | 13.17 dB | 433 |
| silence | int16, S=1 | 72.90 dB | 0 |
| silence | int8, S=1 | 24.64 dB | 0 |
| silence | int8, S=0.5 | 30.66 dB | 0 |
| silence | int8, S=0.25 | 36.74 dB | 0 |

Across all 144 clips, the maximum absolute sample was 0.75275. Aggregate int8 results were: S=1, 30.16 dB SQNR and 0 clipped samples; S=0.75, 32.66 dB and 1 clipped sample; S=0.5, 28.42 dB and 2,807 clipped samples; S=0.25, 12.50 dB and 41,498 clipped samples.

The safest present choice is **16 kHz, int8, S=1.0, anti-alias filter enabled when reducing from 48 kHz**. It gives no clipping across the generated dataset, halves the i16 bandwidth, and stores all 144 raw clips in the current ~3 MB filesystem by raw size (2,304,000 bytes before filesystem overhead). Int16 S=1 is the quality choice, but 144 raw clips require 4,608,000 bytes and therefore need a larger filesystem partition.

## SRAM and PSRAM capacity

The capacity test allocated board buffers and sent only a tiny valid stream, so the results are allocation limits rather than claimed recordings:

- SRAM: 233,000 bytes succeeded; 234,000 bytes failed. The board reported largest free internal block 233,460 bytes.
- PSRAM: 8,257,524 bytes succeeded; 8,260,000 bytes failed. This agrees with the verified 8,388,608-byte PSRAM chip after firmware buffers/allocator overhead.

The full 144-clip int8 raw stream is 2,304,000 bytes and fits PSRAM. The full int16 raw stream is 4,608,000 bytes and also fits PSRAM. Neither fits SRAM.

Raw evidence: `mission2_audio_results.json`, `mission2_capacity_results_tight.json`, and `mission2_audio_experiments.png`.

## Persistent storage status

`cmdSave()` is now implemented in the starter sketch using LittleFS, 4,096-byte writes, flush/close, error handling, and CRC reporting. The pre-power-cycle persistence experiment has now passed physically: all 2,304,000 int8 bytes were stored in PSRAM, `SAVE` reported `n=2304000`, and the immediate flash CRC reported the same CRC as the laptop payload (`b24c1e73`).

Current verified filesystem capacity is 3,014,656 bytes. That is adequate for the raw int8 all-clip stream but not the raw int16 all-clip stream. The pre-power-cycle `SAVE` and post-power-cycle `DUMP flash` checks are both complete and passed.

## Post-power-cycle verification — passed

After the user disconnected all USB cables, waited 15 seconds, and reconnected native USB, COM8 answered `PING`. `INFO` reported PSRAM 8,388,608 bytes, flash 16,777,216 bytes, filesystem total 3,014,656 bytes, and filesystem used 2,318,336 bytes. `CRC psram` returned `n=0`, proving the PSRAM buffer did not survive reset. `DUMP flash` returned exactly 2,304,000 bytes. The recovered CRC was `b24c1e73`, matching the laptop payload, and a byte-by-byte comparison returned exact equality.

Mission 2 is complete. See `MISSION2_CHECKLIST.md` for each README requirement and its evidence.
