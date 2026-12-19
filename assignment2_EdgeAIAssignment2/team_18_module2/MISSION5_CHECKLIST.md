# Mission 5 Checklist — Team 18

- [x] Validate all 144 clip identifiers and six labels.
- [x] Verify Mission 4 dataset shapes `(7199, 40)` and metadata arrays.
- [x] Generate laptop float32 16 kHz filtered reference features.
- [x] Compare COM7 and COM8 with original float32 laptop features.
- [x] Compare COM7 and COM8 with the same reconstructed int8 S=1 samples.
- [x] Repeat int8 S=0.5 at 16 kHz and compare COM8 at a loss-free paced speed.
- [x] Repeat 8 kHz without anti-aliasing and compare COM8 at a loss-free paced speed.
- [x] Preserve failed high-speed alternate runs with CRC/gap/timeout evidence.
- [x] Align features by `first_sample`; no unmatched frames in completed comparisons.
- [x] Aggregate by explicit clip identifiers; do not reshape continuous frames.
- [x] Use reproducible stratified clip-level split: 16 train and 8 test per class.
- [x] Standardise using training data only.
- [x] Run nearest-centroid classifier for laptop and available board configurations.
- [x] Save accuracy, confusion matrices, precision, recall, F1 and misclassified clip IDs.
- [x] Generate comparison heatmaps, per-band CSVs and confusion plots.
- [x] Choose 16 kHz int8 S=1 as the shipping setting using measured results.
- [x] Run alternate S=0.5 and 8 kHz settings on COM7 as well as COM8.
- [ ] Assemble the final PDF, commitment memo and team reflection.

