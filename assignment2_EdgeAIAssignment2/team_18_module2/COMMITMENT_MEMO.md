# Client Commitment Memo — Team 18

## Proposed doorbell configuration

I will ship 16 kHz mono audio with anti-alias filtering, int8 quantisation and `S=1.0`. This produced no clipping in the Team 18 Mission 2 measurements, fit all 144 seconds in the available LittleFS space, and achieved the strongest measured classification result among the tested alternatives. Before hearing audio, the doorbell can use this fixed engineering scale selected from the measured dataset envelope; a production design should also monitor peak/headroom and reduce S only if clipping is detected during calibration.

The reliable real-time interface is the native USB CDC connection, COM8. The USB-UART interface COM7 also passed the clean experiments. The selected stream uses `speed=1`, 320 samples per packet, `store=psram` during recording and `store=none` for feature dataset collection. Full Mission 4 streams returned 7,199/7,199 feature frames on both ports with zero unexpected CRC errors, sequence gaps or UART errors. The COM7 sweep remained reliable through speed 512, but this is only the fastest tested setting, not a measured hardware limit.

The complete recording is stored in LittleFS after `SAVE`: 2,304,000 bytes with CRC `b24c1e73`, and it survived unplug/replug and byte-for-byte flash recovery. Arduino settings were ESP32S3 Dev Module, 16 MB flash, OPI PSRAM, USB CDC On Boot enabled and No OTA (1 MB APP/3 MB SPIFFS). The board reported 8 MB PSRAM and approximately 3 MB filesystem capacity, leaving room for the selected int8 recording but not an equivalent raw int16 recording.

Board features use a 480-sample Hann window, 320-sample hop, 512-point FFT, 40 Mel bands, `abs(X)^2/nfft`, 20 Hz to Nyquist Mel edges, `1e-10` log floor and no MFCC for the main classifier. Optimized mean compute time was approximately 1.62 ms/frame, below the 20 ms hop budget. Returned feature traffic was approximately 9,049 bytes per audio-second.

The optimized board matched NumPy on the same quantised samples with maximum error 0.000139 dB, well inside the 0.05 dB requirement. The nearest-centroid classifier reached 79.17% on laptop int8 features and on both board datasets using the fixed clip-level split. The most likely failure is an overloaded receive/return path at unpaced high-speed streaming; the Mission 1 and Mission 5 fault runs show why speed and pacing must remain controlled.

## Personal confirmation required

Before submission, I will confirm that I understand and can explain the scale-selection decision, packet-loss-safe labelling, nearest-centroid classifier, FFT optimisation and all reported measurements without relying on the laptop.

