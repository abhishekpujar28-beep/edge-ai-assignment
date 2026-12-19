# Final Assignment Audit — Team 18

## Verified complete

- Mission 1 throughput, real-time and failure diagnosis evidence.
- Mission 2 sampling, quantisation, capacity, LittleFS persistence and power-cycle CRC evidence.
- Mission 3 NumPy reference, six plots, baseline, radix-2 FFT, board timing and 0.05 dB comparison.
- Mission 4 full 144-clip streaming, deliberate packet skip, loss accounting, labelled datasets and data card.
- Mission 5 laptop/board comparisons, alternate settings, clip-level split and nearest-centroid results listed in [MISSION5_RESULTS.md](./MISSION5_RESULTS.md).
- Source code, optimized [doorbell_board_starter.ino](./doorbell_board_starter/doorbell_board_starter.ino), [features.h](./doorbell_board_starter/features.h), raw JSON evidence, datasets and plots.

## Still required before submission

- Student review and ownership of the packet-loss-safe label implementation and classifier explanation.
- Assemble one PDF containing Missions 1–5. Every mission record must contain: Aim, Background, Prediction, Method, Observations, Analysis, What we learnt and LLM log.
- Add the one-page client commitment memo covering sampling/filter/format/scale, scale selection, port/speed/real-time margin, flash location/size/settings/space, feature timing/throughput, loss evidence, laptop-board difference and main failure risk.
- Add the LLM log and team reflection describing who held each role in each mission.
- Place all files in `team_18_module2/` and create the required ZIP after the submission method is announced.

## Required artifacts

- Mission records PDF.
- All Python scripts or notebooks.
- Finished Arduino sketch, [features.h](./doorbell_board_starter/features.h), preserved baseline and Arduino Tools settings.
- Clean `.npz` dataset and [data_card.md](./data_card.md).
- Mission 1–5 raw JSON evidence, plots and checklists.
- Commitment memo, LLM disclosure and team reflection.

## Unverified or not claimed

- No maximum failure threshold above COM7 speed 512 is claimed; speed 512 is only the fastest tested zero-loss setting.
- The deliberate packet-loss dataset is not used as clean classification data.

