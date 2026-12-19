# Mission 2 README Requirement Check — Team 18

| README requirement | Evidence/status |
|---|---|
| int16/int8 quantise and pack/unpack | `mission2_audio_experiments.py` contains `quantise`, `pack`, `unpack`, and `dequantise`; syntax checked. |
| 48 kHz and 8 kHz spectrum without filter | Measured Team 18 silence; 6066 Hz source peak and 1934 Hz alias recorded. |
| 8 kHz anti-alias spectrum | Measured; alias removed and 50 Hz hum remained. |
| SQNR word and silence; smaller int8 scale | Measured for int16 S=1 and int8 S=1/0.5/0.25; all-144 aggregate scale check also completed. |
| Choose sampling rate, format, scale | 16 kHz, anti-alias filtering, int8, S=1.0 selected for no clipping and current flash capacity. |
| SRAM capacity | 233,000-byte allocation succeeded; 234,000 failed. |
| PSRAM capacity | 8,257,524-byte allocation succeeded; 8,260,000 failed. |
| Implement `cmdSave()` | Implemented in the starter sketch with chunked LittleFS writes, flush/close, error handling, and CRC response. |
| Fit all 144 clips in flash | 2,304,000-byte int8 recording fit in 3,014,656-byte filesystem. |
| Unplug/replug/dump/CRC | Passed: flash dump 2,304,000 bytes, CRC `b24c1e73`, byte-for-byte exact match. |

## Final status

Mission 2 is complete based on physical evidence. The post-power-cycle result is in `mission2_post_powercycle_results.json`; the recovered bytes are in `team_18_flash_recovered_post_powercycle.bin`.
