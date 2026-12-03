# EM Verification Results

Verification results from experiment runs on the OPS-SAT Engineering Model (EM), ARM32 dual-core SEPP. See [TESTING.md](../TESTING.md) for the test environment. On-orbit flight results live separately in [`flight/`](../flight/).

For previous EM results, see [V3_TO_V4.md](V3_TO_V4.md) (v4) and [V2_TO_V3.md](V2_TO_V3.md) (v3). For the v5 changes, see [V4_TO_V5.md](V4_TO_V5.md). For the v6 changes (postcard scatter fix, flight run script), see [V5_TO_V6.md](V5_TO_V6.md). For the v7 changes (narrowing stage, second-stage filtering removal, sc16 replay input), see [V6_TO_V7.md](V6_TO_V7.md). For the v8 changes (detection-conditional sc16 retention), see [V7_TO_V8.md](V7_TO_V8.md). For the distress detection package on v8, see [V8_TO_V8_DISTRESS_V1.md](V8_TO_V8_DISTRESS_V1.md).

## Distress v1 Verification

EM sessions via SMILE on the self-contained package `exp4023-pretty-DOOMed-v8-distress-v1.tar.gz` (see [V8_TO_V8_DISTRESS_V1.md](V8_TO_V8_DISTRESS_V1.md)). Session 1 runs the shipped `run.cfg`: all five configurations on the two shortest clips, for the execution times on the EM hardware. Sessions 2 to 6 run all 13 clips in chunks, one configuration per chunk. Each chunk is a patch with `run.cfg` only (`make package-distress-chunk`), extracted over the installed package. The SDR was not used.

### Session 1 (clean pass)

Data from SMILE artifact [`pack-flatsat-4023_1795030341`](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/): the downlinked `distress-00001/` directory, the systemd journal of the run (`journal.log`), and the scored results (`results/`).

| Model | Exit | Run time | Model load | STT time | RTF | Peak memory (VmHWM) | Mayday detected |
|---|---|---|---|---|---|---|---|
| `zipformer-small-int8` | 0 | 35 s | 18.4 s | 14.7 s | 1.68 | 119 MiB | 2/2 |
| `parakeet-110m-int8` | 0 | 35 s | 17.1 s | 16.4 s | 1.87 | 207 MiB | 2/2 |
| `parakeet-0.6b-v2-int8-w5` | 0 | 111 s | 44.5 s | 64.3 s | 7.35 | 729 MiB | 2/2 |
| `parakeet-0.6b-v2-int8` | 0 | 112 s | 45.6 s | 64.1 s | 7.32 | 729 MiB | 2/2 |
| `parakeet-0.6b-v2-int8-t2` | 0 | 89 s | 47.4 s | 40.0 s | 4.58 | 729 MiB | 2/2 |

The three Parakeet 0.6B v2 runs use the same model file. `parakeet-0.6b-v2-int8` cuts the audio into 10 s windows and uses one CPU core. `-w5` cuts the audio into 5 s windows, which needs less memory on long clips. `-t2` uses 10 s windows and both CPU cores. Both clips of this test are shorter than 5 s, so each clip is one window with either window length, and `-w5` does the same work as the 10 s config. Each model loads once, before its first clip.

| Model | Clip | Length | STT time | RTF | Mayday detected | Transcript on board |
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

MemAvailable at the start was 967 MiB (MemTotal 1003 MiB). Parakeet 0.6B v2 peaked at 729 MiB (VmHWM). MemAvailable at the start minus this peak gives a margin of 238 MiB. The lowest MemAvailable measured during the run was 256 MiB. In the emulator run of 2026-11-15, on the same two clips, the emulator peaks were 768 MiB to 775 MiB, QEMU included. Thus the emulator peaks were conservative. Each model was released before the next one started, so no two models were in memory at the same time.

Against the emulator run of 2026-11-15, the model load is the part that is slowest on the EM: 17 s to 47 s, 2.4 to 3.9 times slower than on the emulator. On these short clips, the model load is 40% of the run time of Parakeet 0.6B v2 with one thread, and 53% with two threads. With 10 s windows and one thread, the transcription speed of Parakeet 0.6B v2 is the same as on the emulator (RTF 7.3 on the EM, 7.2 on the emulator). On the EM, the 5 s and 10 s windows have the same speed (RTF 7.35 and 7.32), because each clip is shorter than 5 s and is one window with both. On the emulator, the run of the 5 s windows was slower (RTF 11.7), but it also transcribed one window per clip. Thus the window length does not cause this difference. Two threads make it 1.6 times faster (RTF 4.6). No model is real time on the EM: the fastest, Zipformer small, has an RTF of 1.68. The first model started 48 s after the start of the run, because the run script computes the SHA-256 of the models for the manifest.

A second thread drew the ten report cards on board, in approximately 1 s each, and in 1.9 s for one card of the two-thread model. The card thread draws a card while the main thread transcribes the next clip or releases the model.

With these RTFs and model load times, the 830 s of audio of all 13 clips give a full run of approximately 5.3 h: 24 min for Zipformer small, 26 min for Parakeet 110M, 102 min for each one-thread Parakeet 0.6B v2 model, and 64 min for the two-thread model. This is an estimate from two 4 s clips.

![Distress v1 EM session 1](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001-timeline-and-resource.png)

![Run time per model](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001-run-time.png)

![Peak memory per model](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001-peak-memory.png)

![Speed per clip](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001-rtf.png)

![Accuracy against the ground binary](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001-accuracy.png)

Report cards made on board:

| Model | `37977-bainbridge-skiff` | `56367-netarts-pwc` |
|---|---|---|
| `zipformer-small-int8` | ![zipformer-small-int8, 37977-bainbridge-skiff](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001/zipformer-small-int8/37977-bainbridge-skiff/report_card.png) | ![zipformer-small-int8, 56367-netarts-pwc](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001/zipformer-small-int8/56367-netarts-pwc/report_card.png) |
| `parakeet-110m-int8` | ![parakeet-110m-int8, 37977-bainbridge-skiff](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001/parakeet-110m-int8/37977-bainbridge-skiff/report_card.png) | ![parakeet-110m-int8, 56367-netarts-pwc](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001/parakeet-110m-int8/56367-netarts-pwc/report_card.png) |
| `parakeet-0.6b-v2-int8-w5` | ![parakeet-0.6b-v2-int8-w5, 37977-bainbridge-skiff](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001/parakeet-0.6b-v2-int8-w5/37977-bainbridge-skiff/report_card.png) | ![parakeet-0.6b-v2-int8-w5, 56367-netarts-pwc](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001/parakeet-0.6b-v2-int8-w5/56367-netarts-pwc/report_card.png) |
| `parakeet-0.6b-v2-int8` | ![parakeet-0.6b-v2-int8, 37977-bainbridge-skiff](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001/parakeet-0.6b-v2-int8/37977-bainbridge-skiff/report_card.png) | ![parakeet-0.6b-v2-int8, 56367-netarts-pwc](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001/parakeet-0.6b-v2-int8/56367-netarts-pwc/report_card.png) |
| `parakeet-0.6b-v2-int8-t2` | ![parakeet-0.6b-v2-int8-t2, 37977-bainbridge-skiff](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001/parakeet-0.6b-v2-int8-t2/37977-bainbridge-skiff/report_card.png) | ![parakeet-0.6b-v2-int8-t2, 56367-netarts-pwc](data/em-v8-distress-v1/pack-flatsat-4023_1795030341/distress-00001/parakeet-0.6b-v2-int8-t2/56367-netarts-pwc/report_card.png) |

### Session 2 (chunk 1: Zipformer small, all 13 clips, clean pass)

Data from SMILE artifact [`pack-flatsat-4023_1795593207`](data/em-v8-distress-v1/pack-flatsat-4023_1795593207/): the downlinked `distress-00001/` directory, the systemd journal of the run (`journal.log`), and the scored results (`results/`). The patch `exp4023-pretty-DOOMed-v8-distress-v1-chunk1.tar.gz` sets `models=zipformer-small-int8` and `clips=` (all 13 clips). The session ran on 2026-11-25, 07:29:42 to 07:53:26 UTC.

| Model | Exit | Run time | Model load | STT time | RTF | Peak memory (VmHWM) | Distress detected |
|---|---|---|---|---|---|---|---|
| `zipformer-small-int8` | 0 | 1420 s (23.7 min) | 18.5 s | 1398.6 s | 1.685 | 170 MiB | 9/13 |

| Clip | Length | STT time | RTF | Distress detected on board | "MAY DAY" in transcript |
|---|---|---|---|---|---|
| `34749-imagination` | 131.4 s | 222.5 s | 1.69 | Yes | No |
| `35098-midnite-sun-relay` | 54.7 s | 92.3 s | 1.69 | Yes | No |
| `35135-double-time` | 51.0 s | 85.9 s | 1.68 | No | No |
| `35628-miss-yalanda` | 5.4 s | 9.4 s | 1.72 | No | No |
| `37977-bainbridge-skiff` | 4.4 s | 7.6 s | 1.72 | Yes | Yes |
| `41096-kupreanof` | 10.6 s | 17.8 s | 1.68 | Yes | Yes |
| `44865-galveston-capsize` | 31.4 s | 52.6 s | 1.68 | No | No |
| `46250-star-king` | 227.2 s | 381.7 s | 1.68 | Yes | No |
| `46887-surfside-fire` | 14.7 s | 24.8 s | 1.69 | Yes | Yes |
| `48097-oahu-sailboat` | 35.8 s | 60.4 s | 1.69 | Yes | No |
| `53901-captain-billy-haver` | 240.1 s | 403.4 s | 1.68 | Yes | No |
| `56367-netarts-pwc` | 4.3 s | 7.4 s | 1.72 | Yes | Yes |
| `87205-molokai` | 18.9 s | 32.8 s | 1.73 | No | No |

The model exited 0, transcribed all 13 clips (830 s of audio), and drew 13 report cards (median 1085 ms each). No warnings or errors in the log. The 13 transcripts are byte-identical to a SEPP emulator run of the same patch. The on-board detection, which also accepts other distress phrases and approximate matches, flagged 9 of 13 clips. Zipformer small wrote "MAY DAY" in 4 of 13 transcripts.

The estimate from session 1 was 24 min for this model (model load plus RTF 1.68 times 830 s of audio). The run took 23.7 min, and the RTF was 1.68 to 1.73 on all clips, from 4 s to 240 s (1.685 for all the clips together). For Zipformer small, the clip length has a small effect on the RTF. The first model started 5 s after the start of the run, against 48 s in session 1, because the manifest hashes the model files of the selected models only.

The peak memory was 170 MiB, against 119 MiB in session 1. The peak increases with the clip length: most of the increase is at the first long clip (131 s), and the peak increases again at the 227 s and 240 s clips. MemAvailable at the start was 967 MiB and the lowest free memory during the run was 804 MiB.

Against the ground binary (`binary-zipformer-small-int8`), 10 of 13 transcripts differ in a few words. The ship-side WER is 0.739 against 0.734, and the ship-side recall is 4/13 against 5/13: on the ground, the Miss Yalanda clip has the phrase "going down", and on ARM32 it does not. The transcripts of all the models differ slightly between ARM32 and the ground machine. For Zipformer small, one of these differences removes the phrase "going down" from the Miss Yalanda clip. The SEPP emulator reproduces the EM exactly, so it is the reference for the on-board results.

Thread timeline, per-core CPU, and memory, with the memory of the pretty-doomed process:

![Distress v1 EM session 2](data/em-v8-distress-v1/pack-flatsat-4023_1795593207/distress-00001-timeline-and-resource.png)

The 13 report cards drawn on board are in `distress-00001/zipformer-small-int8/<clip>/report_card.png`. The comparative figures are in the comparison below.

### Session 3 (chunk 2: Parakeet 110M, all 13 clips, clean pass)

Data from SMILE artifact [`pack-flatsat-4023_1796119215`](data/em-v8-distress-v1/pack-flatsat-4023_1796119215/): the downlinked `distress-00001/` directory, the systemd journal of the run (`journal.log`), and the scored results (`results/`). The patch `exp4023-pretty-DOOMed-v8-distress-v1-chunk2.tar.gz` sets `models=parakeet-110m-int8` and `clips=` (all 13 clips). The session ran on 2026-12-01, 09:33:39 to 10:00:14 UTC.

| Model | Exit | Run time | Model load | STT time | RTF | Peak memory (VmHWM) | Distress detected |
|---|---|---|---|---|---|---|---|
| `parakeet-110m-int8` | 0 | 1585 s (26.4 min) | 16.9 s | 1564.7 s | 1.885 | 274 MiB | 12/13 |

| Clip | Length | STT time | RTF | Distress detected on board | "Mayday" in transcript |
|---|---|---|---|---|---|
| `34749-imagination` | 131.4 s | 246.7 s | 1.88 | Yes | No |
| `35098-midnite-sun-relay` | 54.7 s | 102.8 s | 1.88 | Yes | Yes |
| `35135-double-time` | 51.0 s | 97.4 s | 1.91 | Yes | Yes |
| `35628-miss-yalanda` | 5.4 s | 10.6 s | 1.95 | Yes | Yes |
| `37977-bainbridge-skiff` | 4.4 s | 8.3 s | 1.88 | Yes | Yes |
| `41096-kupreanof` | 10.6 s | 20.3 s | 1.92 | Yes | Yes |
| `44865-galveston-capsize` | 31.4 s | 58.6 s | 1.87 | No | No |
| `46250-star-king` | 227.2 s | 430.1 s | 1.89 | Yes | No |
| `46887-surfside-fire` | 14.7 s | 28.4 s | 1.94 | Yes | Yes |
| `48097-oahu-sailboat` | 35.8 s | 68.0 s | 1.90 | Yes | No |
| `53901-captain-billy-haver` | 240.1 s | 449.3 s | 1.87 | Yes | No |
| `56367-netarts-pwc` | 4.3 s | 8.2 s | 1.90 | Yes | Yes |
| `87205-molokai` | 18.9 s | 35.9 s | 1.89 | Yes | No |

The model exited 0, transcribed all 13 clips, and drew 13 report cards (median 1085 ms each). No warnings or errors in the log. The 13 transcripts are byte-identical to a SEPP emulator run of the same patch. The on-board detection found 12 of 13 clips. Parakeet 110M wrote "Mayday" in 7 of 13 transcripts. The estimate was 26 min. MemAvailable at the start was 970 MiB and the lowest free memory during the run was 708 MiB.

Against the ground binary, 9 of 13 transcripts differ in a few words. The ship-side WER is 0.423 against 0.426, and the ship-side recall is 10/13 on the EM and on the ground.

![Distress v1 EM session 3](data/em-v8-distress-v1/pack-flatsat-4023_1796119215/distress-00001-timeline-and-resource.png)

### Session 4 (chunk 3: Parakeet 0.6B v2 with two threads, all 13 clips, clean pass)

Data from SMILE artifact [`pack-flatsat-4023_1796124482`](data/em-v8-distress-v1/pack-flatsat-4023_1796124482/). The patch `exp4023-pretty-DOOMed-v8-distress-v1-chunk3.tar.gz` sets `models=parakeet-0.6b-v2-int8-t2` and `clips=`. The first start at 10:05:49 UTC wrote only `distress-00001/manifest.txt` and did not continue. The complete run is `distress-00002/`, on 2026-12-01, 10:28:00 to 11:28:01 UTC by the EM clock. The journal has the complete run only. The EM clock stepped back approximately 60 s at 11:27:16 (`resource.csv`), so the run time of the model process (`exit.txt`, from 10:28:41) is 3561 s by the clock and 3620 s in real time. The pretty-doomed process confirms it with its own timer: "Total time: 3620.0s". The table has the real time. With two threads, the short clips are slower (RTF 4.5 to 4.9) than the long clips (RTF 4.2 to 4.4). Thus the estimate from the two short clips of session 1 was high by 6% for this model.

| Model | Exit | Run time | Model load | STT time | RTF | Peak memory (VmHWM) | Distress detected |
|---|---|---|---|---|---|---|---|
| `parakeet-0.6b-v2-int8-t2` | 0 | 3620 s (60.3 min) | 46.6 s | 3569.9 s | 4.301 | 808 MiB | 12/13 |

| Clip | Length | STT time | RTF | Distress detected on board | "Mayday" in transcript |
|---|---|---|---|---|---|
| `34749-imagination` | 131.4 s | 557.1 s | 4.24 | No | No |
| `35098-midnite-sun-relay` | 54.7 s | 234.5 s | 4.28 | Yes | Yes |
| `35135-double-time` | 51.0 s | 220.1 s | 4.32 | Yes | Yes |
| `35628-miss-yalanda` | 5.4 s | 25.7 s | 4.73 | Yes | Yes |
| `37977-bainbridge-skiff` | 4.4 s | 20.8 s | 4.68 | Yes | Yes |
| `41096-kupreanof` | 10.6 s | 47.5 s | 4.49 | Yes | Yes |
| `44865-galveston-capsize` | 31.4 s | 135.4 s | 4.32 | Yes | Yes |
| `46250-star-king` | 227.2 s | 975.4 s | 4.29 | Yes | No |
| `46887-surfside-fire` | 14.7 s | 66.0 s | 4.50 | Yes | Yes |
| `48097-oahu-sailboat` | 35.8 s | 155.5 s | 4.35 | Yes | No |
| `53901-captain-billy-haver` | 240.1 s | 1026.1 s | 4.27 | Yes | Yes |
| `56367-netarts-pwc` | 4.3 s | 21.3 s | 4.93 | Yes | Yes |
| `87205-molokai` | 18.9 s | 84.5 s | 4.46 | Yes | Yes |

The model exited 0, transcribed all 13 clips, and drew 13 report cards. No warnings or errors in the log. The 13 transcripts are byte-identical to a SEPP emulator run of the same patch. They are also byte-identical to the one-thread run of session 5. Thus the second thread changes the speed only. The estimate was 64 min. MemAvailable at the start was 971 MiB and the lowest free memory during the run was 164 MiB.

The median report card time was 1734 ms, against 1122 ms with one thread. The two STT threads use both cores, so the report card thread must share them.

The timeline uses the EM clock, which stepped back approximately 60 s at 11:27:16. The step falls inside the transcription of `56367-netarts-pwc`, so the plot mixes up the last three STT bars: 987.6 s, 38.4 s, and 46.1 s, against the true 1026.1 s, 21.3 s, and 84.5 s. The time axis ends at approximately 3560 s instead of 3620 s. The STT times in the table are correct.

![Distress v1 EM session 4](data/em-v8-distress-v1/pack-flatsat-4023_1796124482/distress-00002-timeline-and-resource.png)

### Session 5 (chunk 4: Parakeet 0.6B v2, 10 s windows, all 13 clips, clean pass)

Data from SMILE artifact [`pack-flatsat-4023_1796135467`](data/em-v8-distress-v1/pack-flatsat-4023_1796135467/). The patch `exp4023-pretty-DOOMed-v8-distress-v1-chunk4.tar.gz` sets `models=parakeet-0.6b-v2-int8` and `clips=`. The session ran on 2026-12-01, 12:47:32 to 14:31:06 UTC.

| Model | Exit | Run time | Model load | STT time | RTF | Peak memory (VmHWM) | Distress detected |
|---|---|---|---|---|---|---|---|
| `parakeet-0.6b-v2-int8` | 0 | 6174 s (102.9 min) | 42.3 s | 6127.6 s | 7.383 | 803 MiB | 12/13 |

| Clip | Length | STT time | RTF | Distress detected on board | "Mayday" in transcript |
|---|---|---|---|---|---|
| `34749-imagination` | 131.4 s | 969.0 s | 7.38 | No | No |
| `35098-midnite-sun-relay` | 54.7 s | 402.2 s | 7.35 | Yes | Yes |
| `35135-double-time` | 51.0 s | 378.9 s | 7.43 | Yes | Yes |
| `35628-miss-yalanda` | 5.4 s | 40.7 s | 7.50 | Yes | Yes |
| `37977-bainbridge-skiff` | 4.4 s | 32.7 s | 7.36 | Yes | Yes |
| `41096-kupreanof` | 10.6 s | 79.9 s | 7.55 | Yes | Yes |
| `44865-galveston-capsize` | 31.4 s | 233.0 s | 7.43 | Yes | Yes |
| `46250-star-king` | 227.2 s | 1681.7 s | 7.40 | Yes | No |
| `46887-surfside-fire` | 14.7 s | 109.8 s | 7.48 | Yes | Yes |
| `48097-oahu-sailboat` | 35.8 s | 264.7 s | 7.40 | Yes | No |
| `53901-captain-billy-haver` | 240.1 s | 1763.1 s | 7.34 | Yes | Yes |
| `56367-netarts-pwc` | 4.3 s | 32.0 s | 7.42 | Yes | Yes |
| `87205-molokai` | 18.9 s | 139.8 s | 7.38 | Yes | Yes |

The model exited 0, transcribed all 13 clips, and drew 13 report cards (median 1122 ms each). No warnings or errors in the log. The 13 transcripts are byte-identical to a SEPP emulator run of the same patch. Parakeet 0.6B v2 wrote "Mayday" in 10 of 13 transcripts. The estimate was 102 min. MemAvailable at the start was 968 MiB and the lowest free memory during the run was 164 MiB. This margin is the same as in session 4 (164 MiB), the smallest of all the runs. The EM has no swap (SwapTotal is 0), and the run did not stop.

Against the ground binary, 11 of 13 transcripts differ in a few words, and the two shortest clips are identical. The ship-side WER is 0.264 against 0.272, and the ship-side recall is 12/13 on the EM and on the ground.

![Distress v1 EM session 5](data/em-v8-distress-v1/pack-flatsat-4023_1796135467/distress-00001-timeline-and-resource.png)

### Session 6 (chunk 5: Parakeet 0.6B v2, 5 s windows, all 13 clips, clean pass)

Data from SMILE artifact [`pack-flatsat-4023_1796207271`](data/em-v8-distress-v1/pack-flatsat-4023_1796207271/). The patch `exp4023-pretty-DOOMed-v8-distress-v1-chunk5.tar.gz` sets `models=parakeet-0.6b-v2-int8-w5` and `clips=`. The session ran on 2026-12-02, 08:46:17 to 10:27:50 UTC. This session ran on a newer build of the EM kernel (4.9.0 #7 of 2026-12-01). Sessions 1 to 5 ran on the build of 2021-11-12, so the kernel also changed between sessions 5 and 6.

| Model | Exit | Run time | Model load | STT time | RTF | Peak memory (VmHWM) | Distress detected |
|---|---|---|---|---|---|---|---|
| `parakeet-0.6b-v2-int8-w5` | 0 | 6053 s (100.9 min) | 44.5 s | 6004.8 s | 7.235 | 767 MiB | 13/13 |

| Clip | Length | STT time | RTF | Distress detected on board | "Mayday" in transcript |
|---|---|---|---|---|---|
| `34749-imagination` | 131.4 s | 945.9 s | 7.20 | Yes | No |
| `35098-midnite-sun-relay` | 54.7 s | 395.4 s | 7.22 | Yes | Yes |
| `35135-double-time` | 51.0 s | 371.7 s | 7.29 | Yes | Yes |
| `35628-miss-yalanda` | 5.4 s | 36.9 s | 6.80 | Yes | Yes |
| `37977-bainbridge-skiff` | 4.4 s | 32.4 s | 7.30 | Yes | Yes |
| `41096-kupreanof` | 10.6 s | 78.2 s | 7.39 | Yes | Yes |
| `44865-galveston-capsize` | 31.4 s | 226.8 s | 7.24 | Yes | Yes |
| `46250-star-king` | 227.2 s | 1645.7 s | 7.24 | Yes | No |
| `46887-surfside-fire` | 14.7 s | 107.8 s | 7.34 | Yes | Yes |
| `48097-oahu-sailboat` | 35.8 s | 261.0 s | 7.29 | Yes | No |
| `53901-captain-billy-haver` | 240.1 s | 1733.3 s | 7.22 | Yes | Yes |
| `56367-netarts-pwc` | 4.3 s | 32.0 s | 7.43 | Yes | Yes |
| `87205-molokai` | 18.9 s | 137.8 s | 7.28 | Yes | Yes |

The model exited 0, transcribed all 13 clips, and drew 13 report cards (median 1111 ms each). No warnings or errors in the log. The 13 transcripts are byte-identical to a SEPP emulator run of the same patch. The estimate was 102 min. MemAvailable at the start was 970 MiB and the lowest free memory during the run was 208 MiB. The 5 s windows use 35.5 MiB less than the 10 s windows.

The on-board detection gave a detection for all 13 clips. On `34749-imagination`, the detection is an approximate match of "SO" to the command SOS. This is not a distress phrase. The ground scorer gives a ship-side recall of 12/13, the same as the 10 s windows. The ship-side WER is 0.358 against 0.377 on the ground. It is higher than with 10 s windows (0.264). A 5 s window has more words cut at its edges than a 10 s window.

![Distress v1 EM session 6](data/em-v8-distress-v1/pack-flatsat-4023_1796207271/distress-00001-timeline-and-resource.png)

### Comparison of the five configurations

The table has all five configurations on all 13 clips (830 s of audio). Each configuration ran in its own EM session. The scores are from `score.py` on the EM transcripts of all the sessions, in [`comparison/results/`](data/em-v8-distress-v1/comparison/results/). The figures are from `tools/distress/compare_em.py`.

| Model | Model size | Run time | RTF | Peak memory | Lowest free memory | Ship-side WER | Ship-side recall | "Mayday" in transcript |
|---|---|---|---|---|---|---|---|---|
| `zipformer-small-int8` | 27 MiB | 23.7 min | 1.685 | 170 MiB | 804 MiB | 0.739 | 4/13 | 4/13 |
| `parakeet-110m-int8` | 130 MiB | 26.4 min | 1.885 | 274 MiB | 708 MiB | 0.423 | 10/13 | 7/13 |
| `parakeet-0.6b-v2-int8` | 631 MiB | 102.9 min | 7.383 | 803 MiB | 164 MiB | 0.264 | 12/13 | 10/13 |
| `parakeet-0.6b-v2-int8-w5` | 631 MiB | 100.9 min | 7.235 | 767 MiB | 208 MiB | 0.358 | 12/13 | 10/13 |
| `parakeet-0.6b-v2-int8-t2` | 631 MiB | 60.3 min | 4.301 | 808 MiB | 164 MiB | 0.264 | 12/13 | 10/13 |

The ship-side recall is from the ground scorer (`tools/distress/score.py`), not from the on-board detection. "Mayday" in transcript counts the clips with "mayday" in the EM transcript, all speakers. As in the scorer, "may day" and a word one letter from "mayday" also count. The reference of 12 of the 13 clips has "mayday".

- In this test, accuracy increases with the model size. Parakeet 0.6B v2 has a ship-side recall of 12 of 13 clips, Parakeet 110M of 10, and Zipformer small of 4.
- The cost also increases with the model size. With one thread, the run time of Parakeet 0.6B v2 is 4.3 times the run time of Zipformer small. Its peak memory is 4.7 times the peak memory of Zipformer small.
- With one STT thread, Parakeet 110M gives the best balance of accuracy and time. Its recall is 2.5 times the recall of Zipformer small. It uses 12% more time and 104 MiB more memory.
- With two threads, Parakeet 0.6B v2 is 1.7 times faster. The transcripts do not change, and the peak memory is 5 MiB higher. The two threads use both cores.
- No model is real time on the EM. The fastest RTF is 1.685, so the EM needs 1.7 s for each second of audio.
- The EM transcripts are byte-identical to the SEPP emulator for all five configurations. Against the ground binary, the WER difference is less than 0.02. The recall difference is one clip or less.

![Peak memory per model](data/em-v8-distress-v1/comparison/peak_memory.png)

![Run time per model](data/em-v8-distress-v1/comparison/run_time.png)

![Speed per clip](data/em-v8-distress-v1/comparison/rtf.png)

![Accuracy: the EM and the ground binary](data/em-v8-distress-v1/comparison/accuracy.png)

### Verdict

**The distress package runs on the EM.** All five configurations ran on all 13 clips without an error. The run times agree with the estimates from session 1 within 6%. Parakeet 0.6B v2 fits in the EM memory with approximately 164 MiB free. For all five configurations, the EM gives the same transcripts as the SEPP emulator. With two threads, Parakeet 0.6B v2 has a ship-side recall of 12 of 13 clips at an RTF of 4.3. With one thread, Parakeet 110M has a ship-side recall of 10 of 13 clips at an RTF of 1.9.

## v8 Verification

Two live-SDR sessions on the EM via SMILE, both on the `exp4023-pretty-DOOMed-v7-to-v8.tar.gz` patch (`pretty-doomed`, `VERSION`, `config.cfg`) extracted over the v7 installation, with the SDR on and nothing transmitted, on the as-shipped flight configuration (`sdr_keep_sc16=detected`, `doom_force_trigger=false`, narrowing armed, hardware FIR, 6 captures).

### Session 1 (aborted)

Data from SMILE artifact [`pack-flatsat-4023_1786988477`](data/em-v8/pack-flatsat-4023_1786988477/). The v8 banner confirms the patched binary and config ran. Capture 1 completed at full sample counts (4,000,000/4,000,000 I/Q, 320,000/320,000 audio, 20.6 s wall), narrowing ran (peak at +19.29 kHz, EM background), the transcription produced noise fragments (`AND YET`), no command was detected, and the retention policy deleted the raw I/Q: `SC16 deleted` logged after all artifact consumers finished, with the spectrogram, constellation, PSD, and metrics all present in the pack and no `capture.sc16`. The first on-hardware verification of the detected-mode delete path.

The session then ended during capture 2: I/Q delivery stalled at 3,283,171 of 4,000,000 samples (~16.4 s of data) and stayed frozen for 30 s, the 50 s timeout fired, `tb->wait()` hung for 10 s, and the app force-exited, so captures 3 to 6 never ran. Capture 2's directory holds a partial 16.3 s `capture.sc16` and a truncated `capture.wav`, left behind by the abort rather than by the retention policy. The pack also carried zero-byte `transcription.txt`, `scores.txt`, and `summary.txt` for capture 1 although the log shows their content.

![v8 EM session 1](data/em-v8/pack-flatsat-4023_1786988477/run-00001-timeline-and-resource.png)

### Session 2 (clean pass)

Data from SMILE artifact [`pack-flatsat-4023_1787033754`](data/em-v8/pack-flatsat-4023_1787033754/). All 6 captures completed at full sample counts (20-21 s wall each), total 273.0 s against 280.1 s for the v7 run of the same schedule. Every capture transcribed noise fragments, detected nothing, and deleted its sc16 after its artifacts were generated: six `SC16 deleted` lines, six complete artifact sets, no `capture.sc16` anywhere in the pack, populated text files in all six captures, PSD comparison generated, clean `=== Done ===` exit, and no warnings or errors in the log. Received level at the quiet noise floor (I/Q RMS -53.4 dBFS; the v7 session's PRBS pollution was absent).

Neither session 1 anomaly reproduced. The capture 2 stall is a one-off of the IIO delivery path (untouched since v7), and the zero-byte text files point to the SMILE pack racing the force-exited session rather than failed writes.

![v8 EM session 2](data/em-v8/pack-flatsat-4023_1787033754/run-00001-timeline-and-resource.png)

### Verdict

**v8 is verified on the EM and cleared for flight.** The detected-mode delete path executed seven times on hardware across the two sessions (config parse, the `should_keep_sc16` decision on a real capture, artifact-ordered deletion, audit logging). The keep path is accepted on ground validation: it is the same decision function short-circuiting before the delete, differing only in the early return and the `SC16 kept (command detected)` log line, and it is covered by the unit truth table and exercised end to end on the ground against flight-form FM voice input (see [V7_TO_V8.md](V7_TO_V8.md)).

## v7 Flight Package Verification

Data from SMILE artifact [`pack-4023_1784317832`](data/em-v7/pack-4023_1784317832/). The flight build of the v6-to-v7 patch (no replay file, `doom_force_trigger=false`, narrowing armed, hardware FIR) ran once via SMILE with the SDR on and nothing transmitted: the first live-SDR run of the v7 binary on the EM.

All 6 captures completed at full sample counts (4,000,000/4,000,000 I/Q, 320,000/320,000 audio each, 20-22 s wall), matching the v6 cadence. Narrowing ran on every capture; total 280.1 s against 270.0 s for the v6 run of the same capture schedule, about 1.7 s per 20 s capture. No command detected on any capture, sc16 deleted after diagnostics, no DOOM execution, service exit `status=127` as in all archived packs.

Observation: the received level was I/Q RMS -14.3 dBFS against -39.7 dBFS in the v6 run, and the PSD shows a stationary multi-lobed structure with deep nulls, identical across all six captures. The narrowing peak search reported -77 to -78 kHz on every capture, the strongest lobe. No false trigger resulted. Operations' likely explanation is a pseudorandom sequence generator left active from preceding Flatsat tests; its signal level and spectrum type match what was seen. This points to a ground test artifact rather than a property of the flight signal chain, and it did not affect the verification.

![v7 live run](data/em-v7/pack-4023_1784317832/run-00001-timeline-and-resource.png)

![v7 live PSD comparison](data/em-v7/pack-4023_1784317832/run-00001-psd-comparison.png)

**With the replay validation below and this live-SDR run, v7 is verified on the EM and cleared for flight.**

## v7 Validation

Data from SMILE artifact [`pack-4023_1784280414`](data/em-v7/pack-4023_1784280414/). The `exp4023-pretty-DOOMed-v6-to-v7.tar.gz` patch (8.7 MB: `pretty-doomed`, `run`, `VERSION`, `config.cfg`, `input/replay.cs16`) was extracted over the intact v6 installation, models and libraries picked up in place. Single run via SMILE with the EM configuration (`doom_force_trigger=true`, narrowing armed); the `run` script detected `input/replay.cs16` (the Run 5 pass 2 recording `sdr_20260703_205825` in flight `capture.sc16` form, archived byte-identical as [data/em-v7/replay.cs16](data/em-v7/replay.cs16)) and replayed it instead of live capture, so the SDR stayed off.

The EM reproduced the ground reference (the QEMU dress rehearsal below, which ran the same package on the same input):

| Stage | EM result | Ground reference (QEMU) |
|---|---|---|
| Narrowing | peak at -8.27637 kHz, 0.5 s scan+regeneration for the 2 s capture | -8.27637 kHz, identical to the last logged digit |
| Normalization | rms=0.136517, scale=0.73251 | identical to the logged digit |
| Transcription | `LIMA OLFAR FOR VIGILIUM`, call sign token match (`LIMA`), 3.2 s inference | word-identical (the x86 build differs only in the noise tail: `LIMA ALPHAGIUM`) |
| Detection | no command (expected; the recording carries no command phrase) | identical |
| DOOM | force-triggered, `gl-e1m2b` completed (19.3 s) | identical demo |
| Postcard | 2520x1800, 9.2 s | identical |

Total 50.6 s, of which STT model load 18.8 s. This is the first on-hardware measurement of the v7 narrowing phase and it is negligible against the STT stages, as designed. The systemd `status=127` at service exit is identical in all archived EM packs back to April 2026 (pre-existing wrapper behavior, not v7).

![v7 EM run](data/em-v7/pack-4023_1784280414/run-00001-timeline-and-resource.png)

![v7 EM postcard](data/em-v7/pack-4023_1784280414/run-00001-capture-001-postcard.png)

**Verdict: v7 is validated for flight.** The flight patch is the same build with `doom_force_trigger=false` and no `input/replay.cs16` (see the packaging section of [V6_TO_V7.md](V6_TO_V7.md)).

## v7 Local Validation (pre-EM)

Data in [data/local-v7/](data/local-v7/). This run was the ground dress rehearsal of exactly what the EM executed: the `exp4023-pretty-DOOMed-v6-to-v7.tar.gz` patch extracted over a v6-style installation (models and libraries provided by the existing deployment), run as-shipped via `./run` on the ARM32 binary, under QEMU user-mode emulation. The run was repeated against the archived v6 `libs/` exactly as deployed on the EM (the patch ships no libraries; see the packaging section of [V6_TO_V7.md](V6_TO_V7.md)) with identical results.

The package's `input/replay.cs16` (Run 5 pass 2 recording `sdr_20260703_205825`, converted to flight `capture.sc16` form) switched the run to sc16 replay mode automatically. Full sequence in 23.9 s:

| Stage | Result |
|---|---|
| Replay | `input/replay.cs16`, 2 s at 200 kHz effective |
| Narrowing | peak at -8.27637 kHz (injected -8 kHz plus Doppler residual), audio regenerated |
| Transcription | `LIMA OLFAR FOR VIGILIUM`, call sign token match (`LIMA`) |
| Detection | no command (expected; the recording carries no command phrase) |
| DOOM | force-triggered (`doom_force_trigger=true`), demo `gl-e1m2b` completed |
| Postcard | 2520x1800 generated from the replay's I/Q |

The narrowing peak is identical to the x86 reference run of the same input, and the transcription is in the same phonetic-alphabet family (the trailing words differ across runs because GNU Radio scheduling is not bit-deterministic, which shifts the beam search on the noise tail; the leading call-sign token is stable).

![v7 local run](data/local-v7/run-00001-timeline-and-resource.png)

The timeline shows the first ARM32 measurement of the narrowing phase (teal, 0.35 s for a 2 s capture including the sc16 scan and audio regeneration, on QEMU-emulated cores; 0.5 s on the real EM). STT model load 8.4 s, inference 4.2 s, DOOM 6.7 s, postcard 4.6 s.

![v7 local postcard](data/local-v7/run-00001-capture-001-postcard.png)

A second leg (live capture from the SDR emulator into the deployed package, exercising the IIO streaming path on ARM32) was attempted three times and each attempt died at a different point with the documented intermittent QEMU SIGFPE (see [TESTING.md](../TESTING.md)); the streaming flowgraph is unchanged since v6, was validated on the real EM then, and was validated end-to-end against the same emulator on x86 with the Run 5 replays. The live path will be confirmed on the real EM by leaving `input/replay.cs16` out, or on the next flight pass.

## v6 Validation

Data from SMILE artifact [`pack-4023_1775579267`](data/em-v6/pack-4023_1775579267/). The v6 patch fixed a postcard I/Q scatter rendering bug and simplified the run script for flight. The v6 EM run validated both execution paths:

- **Run 1** (3 x 20s, listen-only): all captures, diagnostics, and SC16 cleanup confirmed. Total: 147.3s.
- **Run 2** (3 x 20s, DOOM force-triggered): all 3 DOOM demos ran, postcards generated with smooth I/Q scatter (no stripes). Total: 164.9s.

Capture wall times (20-22s), STT inference (36-45s), and I/Q metrics are consistent with v5. Full v6 EM analysis in [changelog/V5_TO_V6.md](V5_TO_V6.md#v6-results).

## v6 Full Package Verification

Data from SMILE artifact [`pack-4023_1775661470`](data/em-v6/pack-4023_1775661470/). Full v6 SEPP package installed and run with the flight configuration: single run, 6 x 20s captures, `doom_force_trigger=false`.

All 6 captures completed successfully (20-21s each). No command detected (expected). STT inference: 47.0s, 42.3s, 37.2s, 36.2s, 36.0s, 36.2s. SC16 files deleted after diagnostics. Total: 270.0s (~4.5 min). I/Q metrics consistent with previous runs.

![Run 1](data/em-v6/pack-4023_1775661470/run-00001-timeline-and-resource.png)

## v5 Detailed Results

Data from SMILE artifact [`pack-4023_1775155417`](data/em-v5/pack-4023_1775155417/).

## Run Configuration

| | Run 1 (sc16 preserved) | Run 2 (sc16 deleted) |
|---|---|---|
| Captures | 2 x 20s | 6 x 20s |
| sdr_keep_sc16 | true | false |
| Decimation | Hardware FIR (600 kSPS, 3x) | Hardware FIR (600 kSPS, 3x) |
| Process mode | background | background |
| sdr_init_per_capture | false (init once) | false (init once) |
| stt_concurrent_load | true | true |
| doom_force_trigger | true | true |

All runs: 1296 MHz, 200 kHz effective sample rate, 16 kHz audio output, sdr_timeout_multiplier=2.

## Timing Summary

### Run 1 (2 captures, sc16 preserved)

| Metric | Value |
|---|---|
| SDR Config (once) | 6.2s |
| Capture 1 wall time | 20s |
| Capture 2 wall time | 21s |
| STT 1 inference | 40.1s |
| STT 2 inference | 37.4s |
| LPF taps | 97 |
| **Total time** | **130.7s** |

### Run 2 (6 captures, sc16 deleted)

| Metric | Cap 1 | Cap 2 | Cap 3 | Cap 4 | Cap 5 | Cap 6 |
|---|---|---|---|---|---|---|
| Capture wall time | 20s | 20s | 20s | 23s | 23s | 22s |
| STT inference | 48.5s | 51.2s | 41.1s | 36.7s | 36.3s | 36.4s |

SDR Config (once): 4.4s. LPF taps: 97. **Total time: 295.0s.**

## Key Findings

### Once-per-run SDR init

The AD9361 configuration (FIR tap generation, clock chain, analog filter calibration) runs once before the capture loop. Run 2 shows a single 4.4s SDR Config phase, then 6 captures back-to-back with no re-initialization gaps. This saves ~26s compared to v4's per-capture init for 6 captures.

### Near-continuous capture

Captures 1-3 complete in 20s (matching configured duration). Captures 4-6 take 22-23s, likely due to CPU contention from concurrent STT inference. The flowgraph rebuild between captures takes ~17ms (not visible at this scale).

### Two-stage background processing

The STT chain processes captures sequentially (Transcriber is not thread-safe), while DOOM + Postcard fire async on separate threads. The timeline shows STT for capture N+1 starting immediately after STT for capture N completes, with DOOM/Postcard running concurrently.

STT times range from 36-51s. The first two captures (48.5s, 51.2s) are slower, likely due to concurrent SDR capture activity on the other core. Once all captures finish, STT times stabilize at 36-41s.

### sc16 cleanup

Run 2 confirms sc16 files are deleted after each capture's artifacts and postcard are generated. All 6 sc16 deletions logged. Run 1 confirms sc16 preservation with `sdr_keep_sc16=true`.

### Onboard diagnostics

All new v5 artifacts generated successfully for all captures:
- `capture-metrics.csv`: I/Q diagnostics (RMS, peak, PAPR, DC offset, imbalance, zero fraction)
- `capture-psd.csv` + `capture-psd.bmp`: PSD with 7811 Welch segments per capture
- `psd-comparison.bmp`: cross-capture PSD overlay (Run 2)
- Spectrogram and constellation BMPs with axis labels

### Downlink size

| | Uncompressed | tar.gz |
|---|---|---|
| Run 1 (2 captures, sc16 preserved) | 45 MB | ~26 MB |
| Run 2 (6 captures, sc16 deleted) | 33 MB | 23 MB |
| Full toGround (both runs) | 78 MB | 49 MB |

The 6-capture run without sc16 (23 MB compressed) is smaller than v4's 2-capture run with sc16 (~70 MB compressed).

## Run 1: 2 captures, sc16 preserved

![Run 1](data/em-v5/pack-4023_1775155417/run-00001-timeline-and-resource.png)

Two captures back-to-back. SDR Config (4.4s, teal) visible at start. Two-stage pipeline: STT 1 (40.2s) completes, DOOM 1 (20.4s) + Postcard fires async, STT 2 (37.5s) starts immediately. sc16 files preserved (used in postcard blood splatter overlay).

## Run 2: 6 captures, sc16 deleted

![Run 2](data/em-v5/pack-4023_1775155417/run-00002-timeline-and-resource.png)

Six captures on the main thread, near-continuous. STT chain processes sequentially across background threads. DOOM + Postcard exec stages fire async after each STT completes. sc16 deleted after each capture's postcard is generated.

## Regenerating Plots

```bash
python3 scripts/plots/plot_resource.py --batch \
  --input-dir docs/changelog/data/em-v5/pack-4023_1775155417 \
  --output-dir docs/changelog/data/em-v5/pack-4023_1775155417
```

Requires `matplotlib` and `numpy` (`pip install matplotlib numpy`).

Source data: [changelog/data/em-v5/](data/em-v5/).
