# Mission 1 Results — Team 18

## Scope

All measurements below are physical ESP32-S3 transfers using `feat=False`, `store=none`, the supplied `board_link.py`, and the team-18 clip generator. Earlier files were preserved.

## Interfaces

- COM7: CH343 USB-UART bridge, VID:PID `1A86:55D3`.
- COM8: native ESP32-S3 USB, VID:PID `303A:1001`.
- Both passed `PING` and `INFO` at 921600 baud before and after experiments.

## Predictions

At 16 kHz: f32 = 16,000 × 4 = 64,000 B/s; i16 = 16,000 × 2 = 32,000 B/s; i8 = 16,000 × 1 = 16,000 B/s. At 8 kHz: i16 = 16,000 B/s and i8 = 8,000 B/s. A UART with 10 bits per byte at 115,200 baud carries about 11,520 raw B/s before frame overhead.

For win=480, hop=320, fs=16,000, the feature rate is approximately 50 frames/s. A 40-value float feature frame is 8 + 40×4 = 168 payload bytes; with the 13-byte wire header/CRC it is 181 B/frame, approximately 9,050 B/s on the wire. A 13-value MFCC frame is 73 B/frame, approximately 3,650 B/s.

## Measured results

Raw JSON files:

- `mission1_com8_results.json` — original COM8 run, preserved.
- `mission1_com7_results.json` — COM7 baud and packet sweep.
- `mission1_com8_extended_results.json` — COM8 baud and packet sweep.
- `mission1_com7_realtime.json`, `mission1_com8_realtime.json` — real-time checks.
- `mission1_f32_diagnosis_com8.json` — focused repeat.

COM7 i16 speed-0 payload throughput was approximately 11.36 kB/s at 115200, 90.55 kB/s at 921600, and 192.51 kB/s at 2,000,000 baud. COM8 was approximately 556/489/558 kB/s for those configured baud values, showing that native USB is effectively baud-independent.

At `speed=1`, all required formats passed on both ports: 16 kHz f32/i16/i8 and 8 kHz i16/i8 each delivered the full one-second clip with zero board CRC errors, sequence gaps, and sample loss.

## Focused f32 diagnosis

The previous COM8 f32 speed-0 error was repeated. The focused test used the same 16 kHz f32 payload and tested packet sizes 64, 320, and 1024, then repeated 320 at `speed=1`:

| Test | Board result | Accepted samples | Bad CRC | Interpretation |
|---|---:|---:|---:|---|
| speed 0, packet 64 | timeout | 9,152 | 28 | failed |
| speed 0, packet 320 | timeout | 8,640 | 4 | failed |
| speed 0, packet 1024 | timeout | 8,192 | 1 | failed |
| speed 1, packet 320 | end | 16,000 | 0 | passed |

The graph is `mission1_f32_diagnosis.png`; the broader throughput graph is `mission1_throughput.png`.

## Evidence-based conclusion

Packet size alone is not the cause: all three tested packet sizes failed when sent as fast as possible. Pacing is strongly implicated because the same f32 payload and 320-sample packets succeeded at `speed=1`, while all speed-0 tests timed out with CRC errors and incomplete sample counts. The most likely cause is receiver-side saturation or corruption while the laptop sends faster than the board can drain/process the input stream. The board's `uart_errors` counter stayed zero, so a UART hardware overflow is not proven. The exact lower-level cause remains unresolved because the starter sketch does not expose a byte-level RX overflow counter and the CRC errors can occur before a complete frame is accepted.

This is a limitation finding, not a maximum-throughput claim: reliable real-time pacing is demonstrated and is the appropriate design choice for the later missions.

## LLM log entry to adapt

**Prompt:** “For an ESP32-S3 doorbell receiving 16 kHz mono audio, predict the payload bytes per second for float32, int16, and int8, and the raw payload capacity of a 115200-baud 8-N-1 UART. Include the arithmetic and explain frame overhead.”

**Answer used as a prediction:** “The payload rates are 64,000 B/s for float32, 32,000 B/s for int16, and 16,000 B/s for int8. An 8-N-1 UART transmits 10 bits per byte, so 115,200 baud is 11,520 B/s before protocol overhead. The 13-byte protocol overhead reduces useful payload, especially for small packets. These are predictions; the board measurements are the evidence.”

The final PDF should include the exact prompt, the answer received, the date, and the measured comparison. Do not present the prediction as a board measurement.
