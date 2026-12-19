# Mission 4 Results — Nothing Lost — Team 18

## Aim

Stream all 144 Team 18 clips, account for packets, samples and feature frames, deliberately inject packet loss, find a reliable COM7 transmission setting, and produce a labelled feature dataset without overwriting the Mission 2 flash recording.

## Background

The selected stream is 16 kHz, anti-aliased, int8, `S=1.0`, `win=480`, `hop=320`, `nfft=512`, 40 log-Mel values, `mfcc=0`, 320 samples per packet, features enabled and `store=none`. The concatenated payload is 144 seconds and 2,304,000 bytes.

## Prediction

- Data packets: `2,304,000 / 320 = 7,200`, plus one END frame.
- Loss-free board `frames_ok`: 7,201 including END.
- Feature frames: `1 + floor((2,304,000 - 480) / 320) = 7,199`.
- Feature wire rate: `7,199 * 181 / 144 = 9,048.7 bytes/audio-second`.

## Method

The Team 18 clips were generated using `clip_list(18)` and `get_clip(..., fs=16000, antialias=True)`, quantized with `round(x*127)` to int8, and concatenated into `mission4_team18_all144_i8_s1_payload.bin`. Full streams were run on COM7 and COM8 at `speed=1`, and on COM7 at speeds 1, 2, 4, 8, 16, 32, 64, 128, 256 and 512. The deliberate skip run omitted sequence numbers 10, 11 and 200. All runs used `store=none`. Labels use the first sample of each returned feature frame; frames crossing a clip boundary are counted separately and assigned to the clip containing their start sample.

## Observations

### Full 144-clip streams

| Port | Packets sent | Board frames_ok | Samples | Expected/received features | CRC / gaps / UART | Elapsed | Mean compute |
|---|---:|---:|---:|---:|---|---:|---:|
| COM7, speed 1 | 7,200 | 7,201 | 2,304,000 | 7,199 / 7,199 | 0 / 0 / 0 | 144.100 s | 1,623.9 us |
| COM8, speed 1 | 7,200 | 7,201 | 2,304,000 | 7,199 / 7,199 | 0 / 0 / 0 | 144.087 s | 1,619.5 us |

Both runs ended normally (`why=end`). COM7 maximum lag was 0.0476 s and COM8 maximum lag was 0.0832 s. Returned feature data was 1,303,019 bytes, or 9,048.7 bytes per audio-second.

### Deliberate packet skip

The host intentionally skipped exactly sequence numbers `[10, 11, 200]` on COM7. The board reported exactly 3 sequence gaps, zero CRC errors, zero UART errors and no duplicate packets. It received 2,303,040 samples and 7,196 feature frames, exactly 960 samples and 3 frames below the loss-free result. The returned stream ended normally. `first_sample` therefore becomes 960 samples behind the original timeline after the gaps; labels must use packet-loss-aware timeline accounting rather than blindly trusting the shifted board counter.

This is confirmed deliberate loss, not a timeout: the board summary arrived with `why=end`, and the three missing sequence numbers match the injected list exactly.

### COM7 speed sweep

| Speed | Packets | Features | Samples | CRC / gaps / UART | Elapsed | Mean compute | Result |
|---:|---:|---:|---:|---|---:|---:|---|
| 1 | 7,200 | 7,199 | 2,304,000 | 0 / 0 / 0 | 144.082 s | 1,623.9 us | reliable |
| 2 | 7,200 | 7,199 | 2,304,000 | 0 / 0 / 0 | 72.094 s | 1,636.8 us | reliable |
| 4 | 7,200 | 7,199 | 2,304,000 | 0 / 0 / 0 | 36.072 s | 1,657.4 us | reliable |
| 8 | 7,200 | 7,199 | 2,304,000 | 0 / 0 / 0 | 26.059 s | 1,665.9 us | reliable |
| 16 | 7,200 | 7,199 | 2,304,000 | 0 / 0 / 0 | 26.059 s | 1,666.1 us | reliable |
| 32 | 7,200 | 7,199 | 2,304,000 | 0 / 0 / 0 | 26.061 s | 1,666.0 us | reliable |
| 64 | 7,200 | 7,199 | 2,304,000 | 0 / 0 / 0 | 26.059 s | 1,666.0 us | reliable |
| 128 | 7,200 | 7,199 | 2,304,000 | 0 / 0 / 0 | 26.040 s | 1,666.0 us | reliable |
| 256 | 7,200 | 7,199 | 2,304,000 | 0 / 0 / 0 | 26.048 s | 1,666.0 us | reliable |
| 512 | 7,200 | 7,199 | 2,304,000 | 0 / 0 / 0 | 26.043 s | 1,666.0 us | reliable |

No loss was observed through the highest tested speed, 512. Therefore the fastest experimentally verified zero-loss setting is COM7 speed 512, but no failure threshold was established. From speed 8 onward, elapsed time stops reducing and is close to the board compute time for 7,199 frames. This identifies feature computation, not the input pipe, as the limiting stage in this experiment.

### Flash preservation

Read-only flash checks on COM7 and COM8 still reported 2,304,000 bytes and CRC `b24c1e73`. No Mission 4 command used `SAVE`.

## Analysis

The packet accounting is exact in the loss-free runs: 7,200 data packets produce 2,304,000 samples and 7,199 whole feature frames. The skip experiment independently validates the sequence-gap counter and demonstrates why labels cannot be advanced solely from the board's post-gap `first_sample`. CRC errors and sequence gaps measure different faults; this run had sequence gaps caused by deliberate omission and no CRC corruption. The speed sweep provides a lower bound on reliable speed, not the absolute maximum, because no loss occurred by speed 512.

The generated loss-free datasets are [mission4_com7_dataset.npz](./mission4_com7_dataset.npz) and [mission4_com8_dataset.npz](./mission4_com8_dataset.npz). Raw JSON evidence is in [mission4_results.json](./mission4_results.json), [mission4_speed_followup.json](./mission4_speed_followup.json) and [mission4_speed_high.json](./mission4_speed_high.json).

## What we learnt

Reliable packet and feature accounting requires checking host packet counts, board sequence counters, board sample counts, returned feature counts and termination reason together. A missing packet does not create a CRC error, and a shifted `first_sample` after loss can corrupt labels unless the original packet timeline is reconstructed.

## LLM log

The LLM helped inspect the README, derive expected counts, prepare the experiment harness, parse serial evidence, and draft this documentation. It did not invent measurements. The physical board runs, firmware upload, and interpretation of the actual counters were performed by the student. The packet-loss-safe labelling logic is a student-owned assignment requirement; the student must review and take ownership of the final implementation and explain it in the submission. Existing Mission 1–3 evidence and the Mission 2 flash CRC were preserved.

