---
title: "On-Board Distress Call Detection on ESA's OPS-SAT PRETTY"
subtitle: "EM test report. First test: three speech-to-text models, in five configurations, on two distress calls, package exp4023-pretty-DOOMed-v8-distress-v1."
date: "EM session of 2026-11-18"
---

## Purpose

This first test measures the execution time and the memory of three speech-to-text models, in five configurations, on the OPS-SAT Engineering Model (EM). Each configuration transcribed the two shortest of the 13 recorded US Coast Guard distress calls of the test set. The program then searched each transcript for distress phrases. The results give the estimates for the full run on all 13 calls.

## Abbreviations

| Term | Meaning |
|---|---|
| EM | Engineering Model: the ground copy of the OPS-SAT PRETTY spacecraft, on the TU Graz flatsat. |
| SEPP | The payload computer of the spacecraft: ARM32, two cores, 1 GB of memory. |
| SMILE | The ground system that sends the experiment packages to the EM and returns the results. |
| STT | Speech to text. |
| Distress phrase | A word or words of a fixed list that a vessel in distress says: "mayday", "pan pan", "SOS", "help", the types of distress (for example "fire", "flooding", "sinking", "aground", "man overboard"), "taking on water", and "going down". "Mayday" is one distress phrase of the list. |
| RTF | Real-time factor: the transcription time divided by the audio time. An RTF of 1 is real time. |
| WER | Word error rate: the number of wrong, missing, and extra words, divided by the number of words in the reference transcript. |
| Ship-side | Only the words of the vessel in distress and of the other stations, not the words of the Coast Guard. The ship-side WER and recall use these words only. The model transcripts have no speakers: each model word takes the speaker of the reference word that it aligns with. |
| Recall | The number of clips with a distress phrase in the ship-side EM transcript, out of the clips scored: here 2 of 2. The scoring runs on the ground, after the downlink. |
| Report card | A PNG image that the program makes on board for each clip: the result, the spectrogram, the STT windows with a distress phrase, and the matched phrases. |
| Ground binary | The same source code, configurations, and models, built for and run on a ground computer, for the comparison. |
| CPU | Central processing unit. The SEPP has two CPU cores. |
| VmHWM | The peak memory of a process, from Linux. |
| MemAvailable, MemTotal | The memory that the system can give to processes without swap, and the total memory of the system, from Linux. |
| QEMU | The emulator of the ARM32 SEPP on the ground. |
| SHA-256 | A checksum that identifies a file. |
| UTC | Coordinated Universal Time. |
| MiB | Mebibyte, 2^20 bytes. |

## Results

The data comes from the SMILE artifact of the EM session of 2026-11-18: the run directory downlinked from the EM, the system journal of the run, and the transcripts scored on the ground.

| Configuration | Exit | Run time | Model load | STT time, both clips | RTF | Peak memory (VmHWM) | Mayday detected |
|---|---|---|---|---|---|---|---|
| `zipformer-small-int8` | 0 | 35 s | 18.4 s | 14.7 s | 1.68 | 119 MiB | 2/2 |
| `parakeet-110m-int8` | 0 | 35 s | 17.1 s | 16.4 s | 1.87 | 207 MiB | 2/2 |
| `parakeet-0.6b-v2-int8-w5` | 0 | 111 s | 44.5 s | 64.3 s | 7.35 | 729 MiB | 2/2 |
| `parakeet-0.6b-v2-int8` | 0 | 112 s | 45.6 s | 64.1 s | 7.32 | 729 MiB | 2/2 |
| `parakeet-0.6b-v2-int8-t2` | 0 | 89 s | 47.4 s | 40.0 s | 4.58 | 729 MiB | 2/2 |

The three Parakeet 0.6B v2 runs use the same model file. `parakeet-0.6b-v2-int8` cuts the audio into 10 s windows and uses one CPU core. `-w5` cuts the audio into 5 s windows, which needs less memory on long clips. `-t2` uses 10 s windows and both CPU cores. Both clips of this test are shorter than 5 s, so each clip is one window with either window length, and `-w5` does the same work as the 10 s config. Each configuration loads its model once, before its first clip.

| Configuration | Clip | Length | STT time | RTF | Mayday detected | Transcript on board |
|---|---|---|---|---|---|---|
| `zipformer-small-int8` | `37977-bainbridge-skiff` | 4.4 s | 7.4 s | 1.67 | Yes | MAY DAY MAY DAY MAY DAY |
| `zipformer-small-int8` | `56367-netarts-pwc` | 4.3 s | 7.3 s | 1.69 | Yes | MAY DAY MAY DAY MAY DAY JETS HERE DOWN |
| `parakeet-110m-int8` | `37977-bainbridge-skiff` | 4.4 s | 8.3 s | 1.86 | Yes | Mayday, mayday May day. |
| `parakeet-110m-int8` | `56367-netarts-pwc` | 4.3 s | 8.1 s | 1.88 | Yes | Mayday Mayday May get down. |
| `parakeet-0.6b-v2-int8-w5` | `37977-bainbridge-skiff` | 4.4 s | 32.4 s | 7.30 | Yes | Mayday, Mayday, Mayday. |
| `parakeet-0.6b-v2-int8-w5` | `56367-netarts-pwc` | 4.3 s | 31.9 s | 7.39 | Yes | Mayday, meday, melee. Shut skier down. |
| `parakeet-0.6b-v2-int8` | `37977-bainbridge-skiff` | 4.4 s | 32.3 s | 7.28 | Yes | Mayday, Mayday, Mayday. |
| `parakeet-0.6b-v2-int8` | `56367-netarts-pwc` | 4.3 s | 31.7 s | 7.36 | Yes | Mayday, meday, melee. Shut skier down. |
| `parakeet-0.6b-v2-int8-t2` | `37977-bainbridge-skiff` | 4.4 s | 19.6 s | 4.42 | Yes | Mayday, Mayday, Mayday. |
| `parakeet-0.6b-v2-int8-t2` | `56367-netarts-pwc` | 4.3 s | 20.4 s | 4.73 | Yes | Mayday, meday, melee. Shut skier down. |

The session took 7 min 10 s (2026-11-18, 19:25:11 to 19:32:21 UTC). All five configurations exited 0 and detected a distress phrase in both clips. Zipformer writes "MAY DAY" as two words, which the detector also matches. The ten transcripts are byte-identical to the transcripts of the SEPP emulator run of 2026-11-15 on the same two clips, and of the later 13-clip emulator runs, and the ship-side WER and recall are the same as on the ground binary for these two clips. No warnings or errors in the logs.

MemAvailable at the start was 967 MiB (MemTotal 1003 MiB). Parakeet 0.6B v2 peaked at 729 MiB (VmHWM). MemAvailable at the start minus this peak gives a margin of 238 MiB. The lowest MemAvailable measured during the run was 256 MiB. In the emulator run of 2026-11-15, on the same two clips, the emulator peaks were 768 MiB to 775 MiB, QEMU included. Thus the emulator peaks were conservative. Each configuration released its model before the next configuration started, so no two models were in memory at the same time.

Against the emulator run of 2026-11-15, the model load is the part that is slowest on the EM: 17 s to 47 s, 2.4 to 3.9 times slower than on the emulator. On these short clips, the model load is 40% of the run time of Parakeet 0.6B v2 with one thread, and 53% with two threads. With 10 s windows and one thread, the transcription speed of Parakeet 0.6B v2 is the same as on the emulator (RTF 7.3 on the EM, 7.2 on the emulator). On the EM, the 5 s and 10 s windows have the same speed (RTF 7.35 and 7.32), because each clip is shorter than 5 s and is one window with both. On the emulator, the run of the 5 s windows was slower (RTF 11.7), but it also transcribed one window per clip. Thus the window length does not cause this difference. Two threads make it 1.6 times faster (RTF 4.6). No model is real time on the EM: the fastest, Zipformer small, has an RTF of 1.68. The first model started 48 s after the start of the run, because the experiment first computes the SHA-256 checksums of all the model files, to record what ran.

A second thread drew the ten report cards on board, in approximately 1 s each, and in 1.9 s for one card of the two-thread configuration. The card thread draws a card while the main thread transcribes the next clip or releases the model.

With these RTFs and model load times, the 830 s of audio of all 13 clips give a full run of approximately 5.3 h: 24 min for Zipformer small, 26 min for Parakeet 110M, 102 min for each one-thread Parakeet 0.6B v2 configuration, and 64 min for the two-thread configuration. This is an estimate from two 4 s clips.

## Figures

The first figure shows the threads, the use of each CPU core, and the memory, over the run. Time 0 is the start of the first configuration, 48 s after the start of the run. Each configuration has two rows: its main thread, which loads the model and transcribes the clips, and its report card thread. The number after "Thread" is the Linux thread ID. The CPU label of a row is the core on which the thread wrote most of its log messages. The threads are not fixed to a core and can change core during a phase, and the two-thread configuration uses both cores (see the CPU panel). The memory panel is in percent of MemTotal (1003 MiB). "Memory Used" is MemTotal minus MemAvailable, and "pretty-doomed (VmRSS)" is the memory of the experiment process. A small dark tick on a row marks a change of core of the thread.

![Threads, CPU, and memory of EM session 1](distress-00001-timeline-and-resource.png)

The run time figure gives the run time of the process of each configuration. "Other" is the time outside the model load and the transcription: reading the audio, detection, the release of the model, the last report card, and the start and exit of the process.

![Run time per configuration](distress-00001-run-time.png)

![Peak memory per configuration](distress-00001-peak-memory.png)

The speed figure shows the RTF of each clip and the median of the two clips. The table gives the RTF of both clips together, so the 5 s windows show 7.34 in the figure and 7.35 in the table.

![Speed per clip](distress-00001-rtf.png)

In the accuracy figure, the ship-side WER is pooled over the 9 reference words of the two clips. A WER above 1 is possible, because extra words also count as errors. Zipformer small writes each "mayday" as two words, "MAY DAY", which gives one wrong word and one extra word for each "mayday".

![Accuracy against the ground binary](distress-00001-accuracy.png)

## Report Cards Made on Board

| Configuration | `37977-bainbridge-skiff` | `56367-netarts-pwc` |
|---|---|---|
| `zipformer-small-int8` | ![zipformer-small-int8, 37977-bainbridge-skiff](distress-00001/zipformer-small-int8/37977-bainbridge-skiff/report_card.png) | ![zipformer-small-int8, 56367-netarts-pwc](distress-00001/zipformer-small-int8/56367-netarts-pwc/report_card.png) |
| `parakeet-110m-int8` | ![parakeet-110m-int8, 37977-bainbridge-skiff](distress-00001/parakeet-110m-int8/37977-bainbridge-skiff/report_card.png) | ![parakeet-110m-int8, 56367-netarts-pwc](distress-00001/parakeet-110m-int8/56367-netarts-pwc/report_card.png) |
| `parakeet-0.6b-v2-int8-w5` | ![parakeet-0.6b-v2-int8-w5, 37977-bainbridge-skiff](distress-00001/parakeet-0.6b-v2-int8-w5/37977-bainbridge-skiff/report_card.png) | ![parakeet-0.6b-v2-int8-w5, 56367-netarts-pwc](distress-00001/parakeet-0.6b-v2-int8-w5/56367-netarts-pwc/report_card.png) |
| `parakeet-0.6b-v2-int8` | ![parakeet-0.6b-v2-int8, 37977-bainbridge-skiff](distress-00001/parakeet-0.6b-v2-int8/37977-bainbridge-skiff/report_card.png) | ![parakeet-0.6b-v2-int8, 56367-netarts-pwc](distress-00001/parakeet-0.6b-v2-int8/56367-netarts-pwc/report_card.png) |
| `parakeet-0.6b-v2-int8-t2` | ![parakeet-0.6b-v2-int8-t2, 37977-bainbridge-skiff](distress-00001/parakeet-0.6b-v2-int8-t2/37977-bainbridge-skiff/report_card.png) | ![parakeet-0.6b-v2-int8-t2, 56367-netarts-pwc](distress-00001/parakeet-0.6b-v2-int8-t2/56367-netarts-pwc/report_card.png) |

## Conclusion

All five configurations run on the EM and detect a distress phrase in both calls. On these two short calls, Parakeet 0.6B v2 fits in memory: the lowest MemAvailable during the run was 256 MiB. The execution times give an estimate of approximately 5.3 h for all five configurations on all 13 calls.
