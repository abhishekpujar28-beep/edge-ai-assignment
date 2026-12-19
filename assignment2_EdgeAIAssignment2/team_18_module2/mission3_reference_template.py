
import numpy as np


def frame_signal(x: np.ndarray, win: int, hop: int) -> np.ndarray:
    N = len(x)

    if N < win:
        return np.empty((0, win), dtype=x.dtype)

    count = 1 + (N - win) // hop
    output = np.empty((count, win), dtype=x.dtype)

    for k in range(count):
        start = k * hop
        output[k] = x[start:start + win]

    return output


def apply_hann(frames: np.ndarray) -> np.ndarray:
    window = np.hanning(frames.shape[1])
    return frames * window


def power_spectrum(frames: np.ndarray, nfft: int) -> np.ndarray:
    X = np.fft.rfft(frames, n=nfft, axis=1)
    return np.abs(X) ** 2 / nfft


def mel_filterbank(fs: int, nfft: int, mels: int) -> np.ndarray:
    mel_min = 2595 * np.log10(1 + 20 / 700)
    mel_max = 2595 * np.log10(1 + (fs / 2) / 700)

    mel_points = np.linspace(mel_min, mel_max, mels + 2)
    hz_points = 700 * (10 ** (mel_points / 2595) - 1)

    freqs = np.fft.rfftfreq(nfft, d=1 / fs)
    filters = np.zeros((mels, len(freqs)))

    for i in range(mels):
        left = hz_points[i]
        center = hz_points[i + 1]
        right = hz_points[i + 2]

        rising = (freqs - left) / (center - left)
        falling = (right - freqs) / (right - center)

        filters[i] = np.maximum(
            0, np.minimum(rising, falling)
        )

    return filters


def log_mel(power: np.ndarray, filters: np.ndarray) -> np.ndarray:
    bands = power @ filters.T
    return 10 * np.log10(np.maximum(bands, 1e-10))


def mfcc_dct(logmel: np.ndarray, mfcc: int) -> np.ndarray:
    mels = logmel.shape[1]

    q = np.arange(mfcc)[:, None]
    m = np.arange(mels)[None, :]

    C = np.cos(
        np.pi * q * (2 * m + 1) / (2 * mels)
    )

    C[0] *= np.sqrt(1 / mels)
    C[1:] *= np.sqrt(2 / mels)

    return logmel @ C.T


def features(x: np.ndarray, fs: int = 16000, win: int = 480,
             hop: int = 320, nfft: int = 512, mels: int = 40,
             mfcc: int = 0) -> np.ndarray:

    frames = frame_signal(x, win, hop)
    windowed = apply_hann(frames)
    power = power_spectrum(windowed, nfft)
    filters = mel_filterbank(fs, nfft, mels)
    logmel = log_mel(power, filters)

    if mfcc > 0:
        return mfcc_dct(logmel, mfcc)

    return logmel
