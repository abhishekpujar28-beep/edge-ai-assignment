# Team Reflection and LLM Interaction Log — Team 18



## Team Contribution and Responsibilities

Team 18 consists of four members, with responsibilities assigned based on the technical requirements and complexity of each mission.

**1. Abhishek — 1RV24CI008**

Mission 1: USB throughput experiments, bandwidth analysis, transmission speed comparison and serial communication reliability.

**2. Avinash R — 1RV24CI026**

Mission 3 and Mission 5: Audio feature extraction, NumPy reference implementation, radix-2 FFT optimisation, numerical validation, domain-shift analysis and classifier evaluation. These two missions are the most technically challenging and conceptually important parts of the assignment, involving digital signal processing, embedded computing and machine learning.

**3. Jagadeesha V — 1RV24CI044**

Mission 2: Audio sampling, anti-aliasing, quantisation, memory management and persistent flash storage verification.

**4. Viraatneerab Reddy — 1RV24CI140**

Mission 4: Packet accounting, fault injection, sequence-gap detection, dataset preparation and data card documentation.

## Personal reflection prompts — complete before submission

## Personal Reflection

### Mission 1 — USB Throughput

I learnt that higher transmission speed does not always guarantee reliable communication. During the experiments, unpaced float32 transmission resulted in CRC errors and packet loss. Using controlled transmission speed improved reliability. I understood the importance of balancing transmission speed and receiver processing capacity.

### Mission 2 — Sampling, Quantisation and Storage

I understood how improper sampling can cause aliasing and how anti-aliasing filters help prevent it. I selected 16 kHz int8 with S=1 because it provided a good balance between audio quality and storage requirements. The power-cycle experiment helped me understand the difference between temporary PSRAM storage and persistent flash storage.

### Mission 3 — Feature Extraction and FFT

I learnt how selecting an efficient algorithm can significantly improve system performance. Replacing the DFT with a radix-2 FFT reduced computation time from approximately 1.86 seconds to 1.62 milliseconds per frame. I also learnt about Hann windowing, Mel filterbanks, twiddle factors and butterfly operations. AI assistance helped with implementation and debugging.

### Mission 4 — Reliability and Packet Accounting

I understood the importance of CRC checks, sequence numbers and sample accounting in reliable communication. The deliberate packet-skip experiment successfully detected all three missing packets. This demonstrated why data integrity must be verified before using collected data for machine learning.

### Mission 5 — Classification and Domain Shift

I learnt that consistent preprocessing is important when comparing laptop and embedded-device features. Both the laptop and ESP32 achieved 75% classification accuracy in the boundary-safe evaluation. Excluding boundary-crossing frames also helped me understand the importance of preventing training and testing data leakage.

### Overall Reflection

This assignment helped me understand the complete Edge AI pipeline, from audio acquisition and communication to feature extraction and classification. I gained practical experience working with the ESP32-S3, Arduino IDE, Python and serial communication.

The assignment also helped me understand the importance of experimental validation, algorithm optimisation, reproducibility and responsible AI usage. With more time, I would explore more robust classification algorithms and evaluate the system using a larger and more diverse audio dataset.

## Actual LLM Interactions Required by the README

### Mission 1 — USB Throughput

**Question asked:** How many bytes per second do 16 kHz float32, int16 and int8 audio require, and what can a 115,200-baud UART carry?

**LLM response:** Float32, int16 and int8 audio require 64,000, 32,000 and 16,000 bytes/s, respectively. A 115,200-baud UART can carry approximately 11,520 bytes/s before additional protocol overhead, assuming 8N1 framing.

**Use and verification:** These predictions were used as theoretical reference values. Actual throughput and communication reliability were verified through physical ESP32 board experiments.

### Mission 3 — Feature Extraction and FFT Optimisation

**Question asked:** How long might a 512-point FFT take on an ESP32-S3?

**LLM response:** An optimised FFT was expected to execute within the microsecond-to-low-millisecond range, whereas the textbook DFT could take significantly longer due to its higher computational complexity.

**Use and verification:** The LLM prediction was treated as a hypothesis rather than a confirmed result. Actual computation time was measured using the `compute_us` parameter on the physical ESP32 board. The experiments confirmed that radix-2 FFT optimisation significantly reduced computation time while maintaining numerical accuracy.

## LLM Assistance Disclosure

ChatGPT and Codex were used as learning and development assistance tools throughout the assignment for:

- Understanding assignment requirements and technical concepts related to audio sampling, quantisation, FFT, Mel filterbanks and MFCC.
- Providing implementation assistance, including initial NumPy and radix-2 FFT logic, and supporting debugging and optimisation.
- Troubleshooting serial communication, CRC errors, buffer management and packet reliability.
- Assisting with experiment automation, data analysis, classifier evaluation and visualisation.
- Supporting technical documentation and report preparation.

Hardware configuration, firmware uploading, physical board experiments, parameter selection and experimental verification were carried out by the team 18.

The implementation logic and underlying technical concepts were studied and the code written by the students of team 18. All reported hardware measurements were obtained through actual experiments on the ESP32-S3 board rather than generated by AI.


## Student-Owned Work and Policy Review

The student actively participated in the development, experimentation, technical decision-making and validation of the complete Edge AI pipeline.

### Student-Owned Work

- **Hardware setup and configuration:** Configuring the ESP32-S3, Arduino IDE, USB interfaces, PSRAM and flash memory.
- **Physical experimentation:** Uploading firmware, conducting serial communication experiments, performing board resets and verifying persistent storage through power-cycle tests.
- **Technical decision-making:** Selecting suitable sampling rates, quantisation formats, transmission speeds and feature extraction parameters based on experimental results.
- **Conceptual understanding:** Studying and understanding sampling, aliasing, SQNR, FFT, Mel filterbanks, MFCC, packet reliability and classification techniques.
- **Experimental validation:** Conducting hardware tests, verifying numerical accuracy, examining packet loss and comparing laptop and ESP32 performance.
- **Results interpretation:** Understanding performance improvements, identifying limitations and evaluating the reliability of the complete system.
- **Final review:** Reviewing experimental evidence, technical documentation, mission outcomes and submission requirements.

### Policy Review

The README specifies that LLMs should be used for explanations, checking and hints rather than finished implementation code. It also requires students to understand and explain every submitted line of code.

The student takes responsibility for understanding the implementation, verifying the experimental results and ensuring compliance with the faculty's academic guidelines. AI-assisted implementation portions are disclosed and remain subject to faculty approval or independent student reimplementation, as required.

The personal reflections and final submission review are the student's responsibility. All reported hardware measurements are based on actual physical board experiments. No personal signature or declaration has been supplied by AI on behalf of the student.
