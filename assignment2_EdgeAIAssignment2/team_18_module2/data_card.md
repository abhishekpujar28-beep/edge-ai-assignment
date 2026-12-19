# Team 18 Dataset Card

## Source and contents

This dataset was generated from the official Team 18 speech pool using `clip_list(18)` and `get_clip()`. It contains 144 one-second clips: 24 clips for each of `on`, `off`, `stop`, `go`, `unknown` and `silence`.

## Stream and preprocessing

Audio was generated at 16 kHz with anti-aliasing, reconstructed/quantized as int8 with `S=1.0`, and streamed with 320 samples per packet. Board features used a 480-sample Hann window, 320-sample hop, 512-point FFT and 40 log-Mel outputs with the README log floor. `store=none` was used during Mission 4. The loss-free dataset contains 7,199 feature frames, saved with `features`, `label`, `clip_id`, `first_sample` and frame numbers.

## Quality and accounting

COM7 and COM8 full streams each received 2,304,000 samples, 7,200 packets and 7,199 expected feature frames. Both ended normally with zero CRC errors, zero sequence gaps, zero UART errors and zero missing features. The generated frame-start label counts are 1,200 each for `on`, `off`, `stop`, `go` and `unknown`, and 1,199 for `silence`; this reflects the 7,199-frame whole-window count and the chosen frame-start policy, not missing audio clips.

Frames are labelled by their first sample. A 480-sample frame can cross a one-second boundary; these boundary-crossing frames are retained and assigned to the clip containing the frame start. In the deliberate skip run, packets 10, 11 and 200 were omitted; the board detected exactly three sequence gaps and returned 3 fewer feature frames. That run is fault-injection evidence, not part of the clean datasets.

## Known limitations and intended use

The speed sweep established zero loss through COM7 speed 512 but did not find a failure threshold. The dataset is one fixed Team 18 speech pool and should not be treated as a broad speaker, room or device benchmark. It is intended for the assignment's laptop-versus-board feature comparison and small classifier experiment, not for production wake-word performance claims. The clean data were collected with the optimized firmware and the board configuration documented in the project status.

## Reproducibility

Use the inner assignment folder, Team 18, the verified ESP32-S3-N16R8 settings, COM7 or COM8, the parameters above, and `mission4_experiments.py`. Raw payload and JSON evidence are preserved beside this card. The Mission 2 flash recording remains separate and has CRC `b24c1e73`.

