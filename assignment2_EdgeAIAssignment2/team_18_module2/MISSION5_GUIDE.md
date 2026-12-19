# Mission 5 Handoff — Laptop vs Board

Mission 4 produced clean labelled datasets at [mission4_com7_dataset.npz](./mission4_com7_dataset.npz) and [mission4_com8_dataset.npz](./mission4_com8_dataset.npz). Mission 5 should use one clean dataset, not the deliberate-skip stream.

1. Load `features`, `label`, `clip_id` and `first_sample` from the `.npz` file.
2. Recompute the NumPy reference features from the same quantized Team 18 audio using the validated Mission 3 parameters.
3. Align by frame start and compare board-versus-laptop maximum and mean absolute error in dB.
4. Split by clip, not by individual frames, to avoid leakage between training and test data.
5. Train the simple classifier required by the README and report class-wise results, confusion matrix and limitations.
6. State explicitly that the 3-packet skip run is fault-injection evidence and is excluded from the clean classifier dataset.

No new physical board action is required to begin the laptop-side Mission 5 comparison. Preserve the existing flash recording and use `store=none` for any later board stream.

