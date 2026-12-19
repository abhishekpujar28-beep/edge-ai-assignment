# Mission 4 Checklist — Team 18

- [x] Predict 7,200 data packets, 2,304,000 samples and 7,199 feature frames.
- [x] Stream all 144 clips on COM7 with `speed=1`, features on and `store=none`.
- [x] Repeat the complete stream on COM8.
- [x] Verify packet, sample, board-frame and feature-frame counts.
- [x] Verify CRC, sequence-gap, duplicate, length and UART counters.
- [x] Run deliberate skip `(10, 11, 200)` and confirm exactly three detected gaps.
- [x] Record the post-gap `first_sample` shift and explain its labelling consequence.
- [x] Generate labelled COM7 and COM8 `.npz` datasets.
- [x] Run the COM7 speed sweep through speed 512 with no observed loss.
- [x] Establish fastest tested zero-loss setting: speed 512. No failure threshold was observed, so no hardware maximum is claimed.
- [x] Verify Mission 2 flash remains 2,304,000 bytes with CRC `b24c1e73`.
- [x] Write the data card.
- [ ] Student final review/ownership of the loss-safe labelling implementation and personal PDF reflection.

