# Mission 4 preparation — Team 18

Mission 3 is complete. Mission 4 requires a fresh physical all-144 stream, a
deliberate packet-loss test, a COM-port speed sweep, labelled feature dataset
generation and a data card.

## Fixed prediction for the selected settings

- Audio: 2,304,000 int8 samples/bytes (`144 * 16000`)
- With `samples_per_packet=320`: 7,200 data packets plus one END frame
- Board `frames_ok` if loss-free: 7,201 including END
- Default feature frames: `1 + floor((2304000-480)/320) = 7199`
- 40-value feature wire size: `13 + 8 + 160 = 181` bytes/frame
- Expected feature wire rate: approximately `7199 * 181 / 144 = 9,048.7` bytes/audio-second

These are predictions; the board must supply the actual counters.

## Required physical experiments

1. Stream all 144 clips at `speed=1`, `feat=True`, `store=none`, `fmt=i8`,
   `scale=1.0`, `fs=16000`, `win=480`, `hop=320`, `nfft=512`, `mels=40`,
   `mfcc=0`, packet size 320. Preserve the full board summary and returned
   feature frames.
2. Repeat with `skip=(10, 11, 200)`. Confirm exactly those three sequence
   numbers are absent and record the resulting `first_sample` discontinuities.
3. On COM7, increase `speed` until loss occurs. Record the fastest zero-loss
   speed. Repeat on COM8 for comparison.
4. Do not issue `SAVE` during Mission 4; preserve the verified Mission 2
   flash recording.

## Dataset and labels

Save `features`, `label`, `clip_id` and `first_sample` for every received
feature frame. Use `first_sample` to map frames to the 144 one-second clips.
Choose and document a rule for frames crossing a clip boundary; a defensible
choice is to label by the frame start and separately count boundary-crossing
frames.

## Data card contents

Record source, team, stream format/settings, frames per class, packet and
feature loss evidence, CRC/sequence evidence, boundary-frame policy, known
problems, and what the dataset must not be used for.

The physical board and both USB interfaces are required for the live runs.
