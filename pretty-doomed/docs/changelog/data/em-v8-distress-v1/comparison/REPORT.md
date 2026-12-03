---
title: "OPS-SAT PRETTY: On-Board Distress Detection on the EM"
subtitle: "Comparison of five speech-to-text models on 13 distress calls. Package exp4023-pretty-DOOMed-v8-distress-v1."
date: "EM sessions of 2026-11-25 to 2026-12-02"
---

## Purpose

This test measures what the PRETTY payload computer can do with on-board voice recognition. Five speech-to-text models transcribed 13 recorded US Coast Guard distress calls on the OPS-SAT Engineering Model (EM). The binary then searched each transcript for distress phrases.

## Test

- Hardware: the EM, ARM32 dual-core SEPP, 1003 MiB of memory, no swap.
- Clips: 13 recorded distress calls, 830 s of audio in total, from 4 s to 240 s.
- Models: Zipformer small (the v8 flight model), Parakeet 110M, and Parakeet 0.6B v2. Parakeet 0.6B v2 ran in three configurations: 10 s windows, 5 s windows, and 10 s windows with two threads.
- Sessions: one EM session per model. A patch with only `run.cfg` selected the model.

## Results

| Model | Size | Run time | RTF | Peak memory | Lowest free memory | Ship-side WER | Recall | "Mayday" found |
|---|---|---|---|---|---|---|---|---|
| Zipformer small | 27 MB | 23.7 min | 1.69 | 170 MiB | 804 MiB | 0.739 | 4/13 | 4/13 |
| Parakeet 110M | 130 MB | 26.4 min | 1.89 | 274 MiB | 708 MiB | 0.423 | 10/13 | 7/13 |
| Parakeet 0.6B v2 | 631 MB | 102.9 min | 7.38 | 803 MiB | 163 MiB | 0.264 | 12/13 | 10/13 |
| Parakeet 0.6B v2, 5 s windows | 631 MB | 100.9 min | 7.24 | 767 MiB | 208 MiB | 0.358 | 12/13 | 10/13 |
| Parakeet 0.6B v2, two threads | 631 MB | 59.4 min | 4.30 | 808 MiB | 163 MiB | 0.264 | 12/13 | 10/13 |

The RTF (real-time factor) is the transcription time divided by the audio time. The WER (word error rate) uses the speech of the vessel only. The recall is the number of clips with a distress phrase in the speech of the vessel.

## Findings

- All five models ran on all 13 clips without an error.
- Accuracy increases with the model size. Parakeet 0.6B v2 finds a distress phrase in 12 of 13 clips, Parakeet 110M in 10, and Zipformer small in 4.
- The cost also increases with the model size. With one thread, Parakeet 0.6B v2 is 4.3 times slower than Zipformer small. It uses 4.7 times more memory.
- On one core, Parakeet 110M gives the best balance of accuracy and time. Its recall is 2.5 times the recall of Zipformer small. It uses 12% more time and 104 MiB more memory.
- With two threads, Parakeet 0.6B v2 is 1.7 times faster. The transcripts and the memory do not change.
- The 5 s windows use 36 MiB less memory than the 10 s windows. The recall does not change, but the WER increases from 0.264 to 0.358.
- No model is real time on the EM. The fastest model needs 1.7 s for each second of audio.
- The EM transcripts are byte-identical to the SEPP emulator for all five models. Against the ground computer, the WER difference is less than 0.02.

## Figures

![Peak memory per model](peak_memory.png)

![Run time per model](run_time.png)

![Speed per clip](rtf.png)

![Accuracy on the EM and on the ground computer](accuracy.png)

## Conclusion

The PRETTY payload computer can run a 0.6B-parameter speech model. Parakeet 0.6B v2 fits in memory with at least 163 MiB free. With two threads, it detects a distress phrase in 12 of 13 calls, at 4.3 times real time. For a result nearer to real time, Parakeet 110M detects 10 of 13 calls at 1.9 times real time, on one core.
