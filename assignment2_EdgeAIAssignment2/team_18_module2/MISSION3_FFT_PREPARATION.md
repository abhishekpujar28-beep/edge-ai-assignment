# Mission 3 FFT preparation

The baseline `FeaturePipeline::dft()` performs approximately `257 * 480`
frequency contributions per frame and calls `cosf` and `sinf` inside the inner
loop. The measured baseline is approximately 1.86 **seconds** per frame. The target is below the
20 ms hop budget.

The exact restricted student-owned function is `FeaturePipeline::dft()` in
[features.h](./doorbell_board_starter/features.h), called from `compute()`.
The preserved baseline is
[features_baseline_mission3_stage3c.h](./doorbell_board_starter/features_baseline_mission3_stage3c.h).
Both files currently have SHA-256
`44C0719CE7E62F30577624DFB7EA06706123127D8AA123CA82D8325152CF07BA`.

## Student implementation plan

Keep the existing `compute()` code after the transform unchanged. Replace only
the transform producer with a radix-2 complex FFT:

1. Copy the windowed real samples into the complex buffer and zero the rest.
2. Apply in-place bit-reversal permutation.
3. For stages `length = 2, 4, ..., nfft`, calculate the stage half-length.
4. Use a precomputed twiddle table or recurrence for the complex rotation.
5. Perform the butterfly: upper value plus/minus rotated lower value.
6. Keep bins `0..nfft/2`; leave the existing power, mel, log and DCT code intact.
7. Compare every output against the NumPy reference before claiming success.

Do not change the Hann window, power normalization, mel construction, log
floor, frame indexing, wire protocol, or Mission 2 storage code.

The implementation boundary is only `dft()`. Keep the existing `re[]` and
`im[]` buffers and write the positive-frequency results back to `re[k]` and
`im[k]` for `k=0..nfft/2`. Do not allocate per frame and do not call `sin()` or
`cos()` inside the transform loop. Validate zero input, an impulse, and the
saved 10-second payload before uploading.

## Acceptance evidence

- Compile through Arduino IDE with the verified ESP32-S3 settings.
- Upload and verify PING/INFO.
- Measure `compute_us` before and after on both COM7 and COM8.
- Compare board and NumPy values within 0.05 dB.
- Repeat the 25 ms/10 ms and 13-MFCC experiments.
