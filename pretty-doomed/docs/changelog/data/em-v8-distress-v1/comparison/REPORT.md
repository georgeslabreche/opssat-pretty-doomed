---
title: "On-Board Distress Call Detection on ESA's OPS-SAT PRETTY"
subtitle: "EM test report. Comparison of three speech-to-text models, in five configurations, on 13 distress calls, package exp4023-pretty-DOOMed-v8-distress-v1."
date: "EM sessions of 2026-11-25 to 2026-12-02"
---

## Purpose

This test measures what the PRETTY payload computer can do with on-board voice recognition. Three speech-to-text models, in five configurations, transcribed 13 recorded US Coast Guard distress calls on the OPS-SAT Engineering Model (EM). The program then searched each transcript for distress phrases.

## Abbreviations

| Term | Meaning |
|---|---|
| EM | Engineering Model: the ground copy of the OPS-SAT PRETTY spacecraft, on the TU Graz flatsat. |
| SEPP | The payload computer of the spacecraft: ARM32, two cores, 1 GB of memory. |
| STT | Speech to text. |
| Distress phrase | A word or words of a fixed list that a vessel in distress says: "mayday", "pan pan", "SOS", "help", the types of distress (for example "fire", "flooding", "sinking", "aground", "man overboard"), "taking on water", and "going down". "Mayday" is one distress phrase of the list. |
| STT window | One part of the audio that the model transcribes at a time, here 10 s or 5 s. |
| RTF | Real-time factor: the transcription time divided by the audio time. An RTF of 1 is real time. The table gives the RTF of all 13 clips together. The speed figure gives the RTF of each clip and the median. |
| WER | Word error rate: the number of wrong, missing, and extra words, divided by the number of words in the reference transcript. Both texts are normalized first: lower case, no punctuation, no filler words, and digits as words. The WER of a model is pooled over the 12 clips that the scoring rules do not exclude. |
| Ship-side | The speech of the vessel in distress and of the other stations, without the Coast Guard. The model transcripts have no speakers: each model word takes the speaker of the reference word that it aligns with. |
| Recall | The number of clips with a distress phrase in the ship-side EM transcript. The scoring runs on the ground, after the downlink. As for "Mayday" found, "may day" and a word one letter from "mayday" count. The other phrases must match exactly. It is not the on-board detection. |
| On-board detection | The number of clips where the program on the EM found a distress phrase, in the speech of all the speakers. It accepts approximate matches: each word of a phrase can differ from the phrase word by one letter, with the same first letter. |
| "Mayday" found | The number of clips with "mayday" in the EM transcript, all speakers. As in the ground scoring, "may day" and a word one letter from "mayday" also count. The reference of 12 of the 13 clips has "mayday". |
| USCG | United States Coast Guard. In the transcript examples, the speaker label of the Coast Guard. |
| VESSEL, OTHER | In the transcript examples, the speaker labels of the vessel in distress and of any other station, for example a vessel that relays the call. |
| Lowest free memory | The lowest MemAvailable during the run: the memory that the system can give to processes without swap, from Linux. |
| Peak memory | The largest resident memory of the process, from Linux (VmHWM). |
| Ground computer | The same source code, configurations, and models, built for and run on a ground machine, for the comparison. Its transcripts are not identical to the EM transcripts. |
| SEPP emulator | An emulation of the ARM32 SEPP on a ground machine (QEMU). |
| MiB | Mebibyte, 2^20 bytes. |

## Test

- Hardware: the EM, ARM32 dual-core SEPP, 1003 MiB of memory, no swap.
- Clips: 13 recorded distress calls, 830 s of audio in total, from 4 s to 240 s.
- Models: Zipformer small (the v8 flight model), Parakeet 110M, and Parakeet 0.6B v2. Parakeet 0.6B v2 ran in three configurations: 10 s windows, 5 s windows, and 10 s windows with two threads.
- Sessions: one EM session per configuration. Between the sessions, a patch changed only the selection of the configuration. The program, the run script, and the configuration files are the same in all the sessions. In the two-thread session, the first start stopped while it wrote its manifest, before the transcription, and the second start completed.
- Kernel: the session of the 5 s windows ran on a newer build of the EM kernel (4.9.0 #7 of 2026-12-01). The other sessions ran on the build of 2021-11-12.

## Results

| Configuration | Size | Run time | RTF | Peak memory | Lowest free memory | Ship-side WER | Recall | On-board detection | "Mayday" found |
|---|---|---|---|---|---|---|---|---|---|
| Zipformer small | 27 MiB | 23.7 min | 1.69 | 170 MiB | 804 MiB | 0.739 | 4/13 | 9/13 | 4/13 |
| Parakeet 110M | 130 MiB | 26.4 min | 1.89 | 274 MiB | 708 MiB | 0.423 | 10/13 | 12/13 | 7/13 |
| Parakeet 0.6B v2 | 631 MiB | 102.9 min | 7.38 | 803 MiB | 164 MiB | 0.264 | 12/13 | 12/13 | 10/13 |
| Parakeet 0.6B v2, 5 s windows | 631 MiB | 100.9 min | 7.24 | 767 MiB | 208 MiB | 0.358 | 12/13 | 13/13 | 10/13 |
| Parakeet 0.6B v2, two threads | 631 MiB | 60.3 min | 4.30 | 808 MiB | 164 MiB | 0.264 | 12/13 | 12/13 | 10/13 |

For Zipformer small, Parakeet 110M, and the 5 s windows, the on-board detection is higher than the recall, mainly because it accepts approximate matches of all the phrases. The ground scoring accepts approximate matches only for "mayday". For Parakeet 0.6B v2 with 10 s windows, with one or two threads, the two are equal. Most of the extra on-board detections are false detections of ordinary words: "five" for "fire", "so" for "SOS", and "around" for "aground". All the extra on-board detections of Parakeet 110M and of the 5 s windows are approximate matches of this type, and three of the five extra detections of Zipformer small. The other two also contain distress phrases from the speech of the Coast Guard, which the ship-side recall leaves out. In Star King, these are the exact phrases "help" and "listing", and "pon pawn", an approximate match of the "pan pan" that the Coast Guard says, together with false approximate matches such as "five". In Oahu sailboat, it is "goin down", an approximate match of the "going down" that the Coast Guard says.

The EM clock stepped back approximately 60 s during the two-thread run. The run time in the table adds this step back. By the EM clock, the run time was 59.4 min.

## Findings

- All five configurations ran on all 13 clips without an error.
- In this test, accuracy increases with the model size. Parakeet 0.6B v2 has a ship-side recall of 12 of 13 clips, Parakeet 110M of 10, and Zipformer small of 4.
- The cost also increases with the model size. With one thread, the run time of Parakeet 0.6B v2 is 4.3 times the run time of Zipformer small. Its peak memory is 4.7 times the peak memory of Zipformer small.
- With one STT thread, Parakeet 110M gives the best balance of accuracy and time. Its recall is 2.5 times the recall of Zipformer small. It uses 12% more time and 104 MiB more memory.
- With two threads, Parakeet 0.6B v2 is 1.7 times faster. The transcripts do not change, and the peak memory is 5 MiB higher.
- The 5 s windows use 35.5 MiB less memory than the 10 s windows. The recall does not change, but the WER increases from 0.264 to 0.358.
- No model is real time on the EM. The fastest model needs 1.7 s for each second of audio.
- The EM transcripts are byte-identical to the SEPP emulator for all five configurations. Against the ground computer, the WER difference is less than 0.02. The recall is the same, except for Zipformer small: 4 clips on the EM and 5 on the ground computer.

## Figures

In the peak memory figure, the dashed line is the MemAvailable at the start of the sessions, the lowest of the five sessions.

![Peak memory per configuration](peak_memory.png)

![Run time per configuration](run_time.png)

![Speed per clip](rtf.png)

![Accuracy on the EM and on the ground computer](accuracy.png)

## Transcript Examples

The examples compare the EM transcripts of three models with the reference transcript. The words are normalized as for the WER: lower case, no punctuation, and digits as words. Each model transcript is aligned with the reference transcript word by word. Read the marks as follows:

- A word without a mark is correct: the model wrote the reference word.
- A word that is <del>struck out</del> is in the reference, but not in the model transcript.
- An <ins>underlined</ins> word is in the model transcript, but not in the reference.
- A wrong word shows as the two together: <del>coast</del> <ins>coastal</ins> means that the model wrote "coastal" where the reference has "coast". A struck-out word alone is a word that the model missed. An underlined word alone is an extra word. When two alignments have the same number of errors, the diff shows one of them, so a wrong word can show next to a reference word that it does not replace.

The errors in the label of each model are the wrong, missing, and extra words. The "maydays found" are the "mayday" words of the reference excerpt that the model wrote.

### Captain Billy Haver: the distress call

The vessel calls "mayday" three times, and the Coast Guard asks for the position. Parakeet 0.6B v2 keeps two of the three "mayday" words, so the ground scoring finds the distress call. Parakeet 110M loses all three, and the ground scoring finds no distress phrase in its ship-side transcript. Zipformer small writes other words for almost all of the excerpt.

<div class="diff"><p><strong>Reference</strong> (words 168 to 203 of 397):</p><p class="transcript"><b>OTHER:</b> one six go ahead <b>VESSEL:</b> mayday mayday mayday <b>USCG:</b> vessel in distress coast guard sector southeast on channel sixteen what is your position and nature of distress <b>OTHER:</b> hey guy what do ya got <b>VESSEL:</b> fishing vessel captain billy haver</p></div>

<div class="diff"><p><strong>Zipformer small</strong> (32 errors in 36 reference words, 0/3 maydays found):</p><p class="transcript">one <ins>sixth</ins> <del>six</del> <ins>goethe</ins> <del>go</del> <ins>no</ins> <del>ahead</del> <ins>and</ins> <del>mayday</del> <ins>i</ins> <del>mayday</del> <ins>am</ins> <del>mayday</del> <ins>and</ins> <del>vessel</del> <ins>see</ins> <del>in</del> <ins>if</ins> <del>distress</del> <ins>i</ins> <del>coast</del> <ins>should</ins> <del>guard</del> <ins>as</ins> <del>sector</del> <ins>little</ins> <del>southeast</del> <ins>persecuted</ins> <del>on</del> <ins>something</ins> <del>channel</del> <ins>to</ins> <del>sixteen</del> <ins>see</ins> what is your <del>position</del> <del>and</del> <ins>perditions</ins> <del>nature</del> <ins>rise</ins> <del>of</del> <ins>he</ins> <del>distress</del> <ins>said</ins> <del>hey</del> <ins>good</ins> <del>guy</del> <ins>bye</ins> what <del>do</del> <del>ya</del> <ins>did</ins> <del>got</del> <ins>it</ins> <del>fishing</del> <ins>cry</ins> <del>vessel</del> <ins>to</ins> <del>captain</del> <ins>make</ins> <del>billy</del> <ins>a</ins> <del>haver</del> <ins>garden</ins></p></div>

<div class="diff"><p><strong>Parakeet 110M</strong> (24 errors in 36 reference words, 0/3 maydays found):</p><p class="transcript">one six go ahead <del>mayday</del> <del>mayday</del> <del>mayday</del> <del>vessel</del> <del>in</del> <del>distress</del> <del>coast</del> <ins>maybe</ins> <del>guard</del> <ins>i&#x27;m</ins> <del>sector</del> <ins>so</ins> <del>southeast</del> <ins>distressed</ins> <del>on</del> <ins>after</ins> <del>channel</del> <ins>these</ins> <del>sixteen</del> <ins>unconscious</ins> what is your position <del>and</del> <del>nature</del> <ins>in</ins> <del>of</del> <ins>such</ins> distress <del>hey</del> <del>guy</del> what do <del>ya</del> <ins>you</ins> got <del>fishing</del> <del>vessel</del> <del>captain</del> <ins>mecca</ins> <del>billy</del> <ins>may</ins> <del>haver</del> <ins>heard</ins></p></div>

<div class="diff"><p><strong>Parakeet 0.6B v2</strong> (21 errors in 36 reference words, 2/3 maydays found):</p><p class="transcript">one six go ahead <del>mayday</del> mayday mayday <del>vessel</del> <del>in</del> <ins>may</ins> <del>distress</del> <ins>ask</ins> <del>coast</del> <ins>coastal</ins> <del>guard</del> <ins>card</ins> sector southeast <del>on</del> <ins>london</ins> <del>channel</del> <ins>center</ins> <del>sixteen</del> <ins>c</ins> what is your position <del>and</del> <del>nature</del> <del>of</del> <ins>in</ins> <del>distress</del> <ins>age</ins> <del>hey</del> <ins>after</ins> <del>guy</del> <ins>sharpest</ins> what do <del>ya</del> <ins>you</ins> got <del>fishing</del> <ins>what</ins> <del>vessel</del> <ins>do</ins> <del>captain</del> <ins>you</ins> <del>billy</del> <ins>got</ins> <del>haver</del> <ins>does</ins></p></div>

### Star King: the position

The call starts with a cut-off "Mayday, may". No model writes it. After the Coast Guard asks for the position, each model writes most of the coordinates, but each transcript has an error in them. Zipformer small leaves out "forty six". Parakeet 110M leaves out "we are forty". Parakeet 0.6B v2 writes "point" for "twenty". Parakeet 0.6B v2 has the fewest errors in the excerpt: 5 of 40.

<div class="diff"><p><strong>Reference</strong> (words 1 to 40 of 534):</p><p class="transcript"><b>VESSEL:</b> mayday may <b>USCG:</b> vessel in distress this is the coast guard channel sixteen what is your position and nature of distress over <b>VESSEL:</b> we are forty six sixteen point seven five one twenty four zero seven point nine zero we&#x27;re in immediate</p></div>

<div class="diff"><p><strong>Zipformer small</strong> (11 errors in 40 reference words, 0/1 mayday found):</p><p class="transcript"><del>mayday</del> <ins>you</ins> <del>may</del> <ins>see</ins> vessel <del>in</del> distress <del>this</del> is the coast <del>guard</del> <ins>garden</ins> channel sixteen what is your position and nature of distress over <del>we</del> <del>are</del> <del>forty</del> <del>six</del> sixteen point seven five one twenty four zero seven point nine zero <del>we&#x27;re</del> <ins>were</ins> in <del>immediate</del> <ins>a</ins></p></div>

<div class="diff"><p><strong>Parakeet 110M</strong> (13 errors in 40 reference words, 0/1 mayday found):</p><p class="transcript"><del>mayday</del> <ins>meeting</ins> <del>may</del> <ins>this</ins> <del>vessel</del> <ins>one</ins> <del>in</del> <ins>to</ins> <del>distress</del> <ins>stress</ins> this is the coast guard <ins>on</ins> channel sixteen what is your position and nature of <del>distress</del> <del>over</del> <del>we</del> <ins>the</ins> <del>are</del> <ins>stress</ins> <del>forty</del> <ins>over</ins> six sixteen point seven five one twenty four zero seven point nine zero we&#x27;re <del>in</del> <del>immediate</del></p></div>

<div class="diff"><p><strong>Parakeet 0.6B v2</strong> (5 errors in 40 reference words, 0/1 mayday found):</p><p class="transcript"><del>mayday</del> <del>may</del> <del>vessel</del> <del>in</del> <ins>vestal</ins> distress this is the coast guard channel sixteen what is your position and nature of distress over we are forty six sixteen point seven five one <del>twenty</del> <ins>point</ins> four zero seven point nine zero we&#x27;re in immediate</p></div>

## Spectrogram Example

The figure shows the spectrogram of the Captain Billy Haver clip and the on-board result of each STT window of Parakeet 0.6B v2. The window from 150 s to 160 s contains the "mayday" calls of the excerpt above.

![Spectrogram of the Captain Billy Haver clip with the on-board STT windows](spectrogram-53901-captain-billy-haver.png)

## Conclusion

On the EM, the PRETTY payload computer runs a 0.6B-parameter speech model. Parakeet 0.6B v2 fits in the memory of the EM with approximately 164 MiB free. With two threads, its ship-side recall is 12 of 13 calls, with 4.3 s of processing for each second of audio. For a result nearer to real time, Parakeet 110M has a ship-side recall of 10 of 13 calls with 1.9 s for each second of audio, with one STT thread.
