"""Validation checks for the student's Mission 3 NumPy reference."""

import numpy as np

from mission3_reference_template import (
    apply_hann, features, frame_signal, log_mel, mel_filterbank,
    mfcc_dct, power_spectrum,
)


def run_checks() -> None:
    # Framing boundaries and whole-frame behavior.
    assert frame_signal(np.zeros(100), 480, 320).shape == (0, 480)
    one = frame_signal(np.arange(480, dtype=np.float32), 480, 320)
    assert one.shape == (1, 480) and one[0, 0] == 0 and one[0, -1] == 479
    two = frame_signal(np.arange(800, dtype=np.float32), 480, 320)
    assert two.shape == (2, 480) and two[1, 0] == 320
    ten = frame_signal(np.arange(160000, dtype=np.float32), 480, 320)
    assert ten.shape == (499, 480)
    assert ten[-1, 0] == 159360 and ten[-1, -1] == 159839

    # Hann endpoints and shape.
    windowed = apply_hann(np.ones((1, 480), dtype=np.float32))
    assert windowed.shape == (1, 480)
    assert np.isclose(windowed[0, 0], 0.0)
    assert np.isclose(windowed[0, -1], 0.0)

    # Spectrum and mel dimensions.
    power = power_spectrum(np.zeros((2, 480), dtype=np.float32), 512)
    assert power.shape == (2, 257)
    assert np.all(power == 0)
    filters = mel_filterbank(16000, 512, 40)
    assert filters.shape == (40, 257)
    lm = log_mel(power, filters)
    assert lm.shape == (2, 40)
    assert np.allclose(lm, -100.0)

    # Full reference shape and optional MFCC shape.
    xhat = np.zeros(160000, dtype=np.float32)
    assert features(xhat).shape == (499, 40)
    assert features(xhat, mfcc=13).shape == (499, 13)

    print("Mission 3 reference checks: PASS")


if __name__ == "__main__":
    run_checks()
