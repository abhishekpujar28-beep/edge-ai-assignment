# Mission 5 Results — Laptop vs Board — Team 18

## Aim

Compare laptop NumPy log-Mel features with ESP32-S3 features, separate quantisation and filtering effects, and evaluate a nearest-centroid classifier without clip-level leakage.

## Background

The Team 18 set contains 144 one-second clips, 24 per class, generated at 16 kHz with anti-aliasing for the selected configuration. The clean Mission 4 board datasets contain 7,199 continuous feature frames of 40 log-Mel values. The board reconstructs int8 samples as `q / 127 * scale`.

## Prediction

Features computed from the same reconstructed quantised samples should agree within the Mission 3 tolerance of 0.05 dB. Comparing the board directly with original float32 audio should show a larger difference because quantisation noise is included. A clip-level split must be used so adjacent frames from one clip cannot appear in both train and test sets.

## Method

The validated Mission 3 NumPy implementation was used with the same framing, Hann window, FFT normalisation, Mel bank and `1e-10` log floor. Laptop features were computed from the original float32 clips and from reconstructed quantised clips. Continuous concatenated features were aligned by `first_sample`; clip aggregation was performed by `first_sample // clip_sample_count`, retaining boundary-crossing frames under the documented frame-start policy.

The classifier uses the per-clip mean and standard deviation of the 40 bands, standardised using training data only, followed by nearest class centroid. A reproducible seed of `20261128` selected 16 training and 8 test clips per class: 96 train clips and 48 test clips, with identical identifiers for all configurations.

## Observations

### Feature comparison

| Comparison | Frames | Max abs dB | Mean abs dB | RMSE dB | Tolerance |
|---|---:|---:|---:|---:|---|
| COM7 vs original float32 16 kHz filtered | 7,199 | 21.071355 | 2.010955 | 3.031417 | not within 0.05 dB |
| COM8 vs original float32 16 kHz filtered | 7,199 | 21.071355 | 2.010955 | 3.031417 | not within 0.05 dB |
| COM7 vs same int8 S=1 samples | 7,199 | 0.000139 | 0.000003 | 0.000005 | pass |
| COM8 vs same int8 S=1 samples | 7,199 | 0.000139 | 0.000003 | 0.000005 | pass |
| COM8 vs same int8 S=0.5 samples | 7,199 | 0.000166 | 0.000003 | 0.000005 | pass |
| COM8 vs same int8 8 kHz unfiltered samples | 3,599 | 0.000060 | 0.000002 | 0.000003 | pass |
| COM8 vs 8 kHz filtered laptop reference | 3,599 | 46.820788 | 8.322748 | 11.643889 | not expected to pass |

COM7 repeated both alternate settings at speed 1 with identical complete counts and the same numerical differences: S=0.5 maximum 0.000166 dB and 8 kHz unfiltered maximum 0.000060 dB.

All comparisons had zero unmatched frames. The large 8 kHz filtered/unfiltered difference is the intended anti-aliasing/domain comparison, not an alignment failure.

### Classifier accuracy

| Configuration | Accuracy |
|---|---:|
| Laptop float32, 16 kHz filtered | 77.08% |
| Laptop int8 S=1, 16 kHz filtered | 79.17% |
| COM7 board int8 S=1, 16 kHz | 79.17% |
| COM8 board int8 S=1, 16 kHz | 79.17% |
| Laptop/COM8 int8 S=0.5, 16 kHz filtered | 72.92% |
| COM7 board int8 S=0.5, 16 kHz filtered | 72.92% |
| Laptop int8 S=1, 8 kHz filtered | 66.67% |
| Laptop/COM8 int8 S=1, 8 kHz unfiltered | 64.58% |
| COM7 board int8 S=1, 8 kHz unfiltered | 64.58% |

The baseline COM7 and COM8 predictions are identical on the fixed test split. The raw JSON contains confusion matrices, precision, recall, F1 and misclassified clip IDs for every configuration. The clean 16 kHz S=1 board feature path is therefore suitable for this assignment classifier; the 8 kHz unfiltered alternative is weaker and has a large domain difference relative to the filtered laptop reference.

## Analysis

The board-vs-NumPy same-sample results are far below 0.05 dB, so the optimized radix-2 FFT and board implementation preserve the reference numerical convention. The 2.01 dB mean difference against original float32 audio is caused primarily by quantisation/reconstruction, not by board arithmetic. The classifier results support shipping 16 kHz int8 S=1: it matched the float32 baseline closely, matched both board ports exactly on the selected split, and outperformed S=0.5 and 8 kHz alternatives.

The 7,199 continuous frames were not reshaped into 144 equal blocks. Frame starts and clip IDs were used explicitly, including frames that cross one-second boundaries. The deliberate Mission 4 packet-skip stream was excluded from training and testing.

## What we learnt

Numerical feature agreement and classification agreement are separate checks. A board can agree with NumPy on identical quantised samples while differing from the original float32 reference because the ADC representation has changed. Anti-alias filtering materially changes 8 kHz features, so the laptop reference must use the same physical preprocessing as the board setting being evaluated.

## LLM log

ChatGPT supplied complete implementation code for the NumPy reference functions and radix-2 FFT changes. Codex assisted with experiment automation, validation, classifier implementation, comparison plots and documentation. No experimental result was fabricated. The final submission must include the student's own explanation of nearest-centroid classification, clip-level splitting, packet-loss-safe labels and the team reflection, and must resolve the faculty-policy question about restricted AI-generated code.

## Boundary-safe evaluation

The continuous stream contains 143 of 7,199 frames whose 480-sample window crosses a one-second clip boundary. The documented frame-start policy retained these frames and produced 79.17% for laptop int8 S=1 and both board datasets. A second evaluation excluded the 143 crossing frames while keeping the same clip-level split and training-only standardisation; laptop, COM7 and COM8 each produced 75.00%. Both results are retained in `mission5_results.json`. The baseline board confusion matrix has go recall 0.50 and unknown recall 0.375; four of eight go clips were predicted as on, and four of eight unknown clips were predicted as go.

