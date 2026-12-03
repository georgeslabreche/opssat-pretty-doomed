# Distress call clips

Ground truth and model comparison for the distress call evaluation (issue #142). This folder holds the clip manifest, the clip audio, one reference transcript per clip, and the scripts that transcribe the clips with candidate speech-to-text models and score the outputs.

## Contents

| Path | Description |
|---|---|
| `clips.tsv` | Input list: DVIDS ID, short name, and page URL. |
| `build_manifest.py` | Reads each DVIDS page and writes `manifest.tsv`. Python standard library only. |
| `manifest.tsv` | Media URL, SHA-256, length, date taken, location, credit, and license marking per clip. |
| `labels.tsv` | Ground-truth labels per clip: `label` (distress for all 13) and `says_mayday` (whether the word is spoken, set by ear on 2026-11-04). |
| `clips/` | The original MP3 of each clip, as downloaded from DVIDS. |
| `prepare_clips.sh` | Checks each clip in `clips/` against its SHA-256, and converts it to 16 kHz mono WAV. Downloads a clip that is not in `clips/`. |
| `reference/` | One reference transcript per clip, `<id>-<name>.txt`. |
| `audio/` | WAV output of `prepare_clips.sh`. Gitignored. |
| `phrases.txt` | The distress phrase list, fixed before scoring. |
| `models.tsv` | The candidate models: archive, SHA-256, model files, and decoding method. |
| `fetch_models.sh` | Downloads each model in `models.tsv`, checks its SHA-256, and extracts it. |
| `models/` | Output of `fetch_models.sh`. Gitignored. |
| `requirements.txt` | Pinned Python packages for `transcribe.py`. |
| `transcribe.py` | Transcribes each clip with each model. Writes the output, the real-time factor, and the peak memory to `results/`, in the output directory. |
| `scoring.py` | The scoring rules: normalization, alignment, WER per speaker, and phrase matching. Python standard library only. |
| `score.py` | Scores the outputs in `results/` against the references. Writes `per_clip.tsv`, `summary.tsv`, and `RESULTS.md`. |
| `window_sweep.sh` | Scores Parakeet 0.6B v2 with 5, 10, 15, and 30 s windows. Writes `results/window-sweep/`. |
| `run_binary.sh` | Runs the pretty-doomed binary with the EM configs on the ground, in Docker. Writes `results/binary-<model>/`. |
| `import_em.py` | Imports an EM run (`toGround/distress-NNNNN/`) into `results/em-<model>/`. `--label` and `--machine` name an emulator run. |
| `report.py` | Report of one EM or emulator run, with figures: the thread timeline with per-core CPU and memory (`plot_resource.py`, the figure of the DOOM runs), peak memory, the report cards made on board, speed, and accuracy. Writes `reports/<label>/`. |
| `mem_headroom.py` | Free memory of the SEPP in past EM and flight runs, and the margin of each distress config. Writes the tables of `results/MEMORY.md`. |
| Output directory | [`pretty-doomed/docs/distress/`](../../pretty-doomed/docs/distress/): `results/` (model outputs and scores) and `reports/` (emulator run reports). The scripts write there by default. Only source code and input data are in `tools/distress/`. |
| `runtime.py` | Run time of a model with the clock steps of the EM added back. Python standard library only. |
| `compare_em.py` | Comparison figures of the EM runs: peak memory, run time, speed per clip, and accuracy. |
| `transcript_diff.py` | Word diff of the EM transcripts against the reference, for the transcript examples of the report. |
| `plot_spectrogram.py` | Spectrogram of a clip with the on-board result of each STT window. |
| `paths.py` | The output paths of the tools. |
| `tests/` | Unit tests for `scoring.py`, `import_em.py`, and `runtime.py`. |

## Clips

The 13 clips are real distress calls that the US Coast Guard released on DVIDS. Each clip page carries the DVIDS public-domain marking (`public_domain` column), so the original MP3s are committed in `clips/`. The repo copy keeps the evaluation reproducible if DVIDS removes a clip. The `media_url` column gives the source of each file, and the SHA-256 check makes sure that the committed files are the same files. The WAVs are not committed, because `prepare_clips.sh` makes them again from the MP3s.

## Labels

Every clip is a confirmed distress call, so the clip-level label is distress for all 13. The label comes from the source and needs no listening. A clip is a detection when the detector finds a distress phrase anywhere in it, whether or not the word "mayday" is spoken: "swamped, going down" in the Oahu clip is a distress call. `labels.tsv` also records whether the word "mayday" is spoken, set by ear. It is spoken in 12 clips. The Oahu caller states the emergency without it ("swamped", "going down"). This gives a second, word-level metric, and it shows that a mayday-only detector misses real distress calls. The false-positive rate comes from non-distress sets that are also labeled by their source (MARTTS routine traffic, ATCO2).

The distress phrase list must come from standard distress vocabulary (IMO SMCP, and phrases such as "taking on water", "sinking", "going down", "fire", and "capsized"). Do not tune it to the words in these 13 clips, because the recall would then fit the test set.

The F/V Scandies Rose recording is not in this manifest. It is the last transmission of a crew that was lost. It is for evaluation only, and its audio and transcript must stay out of all public material.

## Usage

```bash
./prepare_clips.sh              # checks clips/ and writes WAVs to tools/distress/audio/
./build_manifest.py             # rebuilds manifest.tsv from clips.tsv
./fetch_models.sh               # downloads and checks the models (about 2.2 GB)
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python transcribe.py  # writes results/<model>/
python3 score.py                # writes results/per_clip.tsv, summary.tsv, and RESULTS.md
python3 -m unittest discover -s tests
./window_sweep.sh               # writes results/window-sweep/
./run_binary.sh                 # writes results/binary-<model>/ (needs Docker)
python3 import_em.py <toGround/distress-NNNNN>   # writes results/em-<model>/
```

`prepare_clips.sh` requires `shasum` and `ffmpeg`, and `curl` for a clip that is not in `clips/`. To add a clip, add a row to `clips.tsv` and run `build_manifest.py`, then `prepare_clips.sh`, and commit the new MP3. A SHA-256 that changes on a page check means that DVIDS replaced a file. Keep the committed file, and record the change in the manifest.

## Reference transcripts

The reference transcripts are only for the word error rate (WER). Recall and the false-positive rate do not use them. Each file starts with a header, then the transcript, one sentence or speaker turn per line:

```
# id: 41096
# name: kupreanof
# status: draft
# source: <how the text was made>

Mayday, Mayday, Mayday.
This is the ...
```

| Header | Values |
|---|---|
| `status` | `draft`: machine output, not checked. `checked`: corrected by ear against the audio. |
| `source` | How the text was made. Set it to the person or method that checked it when `status` is `checked`. |
| `wer` | Optional. `exclude`: the clip is not used for the WER because most of its speech is unintelligible. The clip is still used for recall. |

The drafts are Parakeet TDT 0.6B v2 output. It was the most accurate model in the ground test of 2026-10-01. The drafts are only a starting point: the WER must use only files with `status: checked`. A transcript that is checked only in part must say so in `source`, for example: "caller turns checked by ear, USCG turns draft".

To check a transcript:

1. Listen to the clip, and correct the text. Write what is said, not what is meant. Write "[unintelligible]" for speech that cannot be understood. Write every number as words, the way it is said, for example "channel one six", "forty six sixteen point seven five", or "zero four fifty one". Do not use hyphens in numbers.
2. Start each line with a speaker label: `VESSEL:` for the vessel in distress, `USCG:` for a Coast Guard station, or `OTHER:` for any other station, for example a vessel that relays the call or comes to help.
3. Set `status: checked`.

Before it calculates the WER, the scorer normalizes the reference and the model output in the same way:

- It ignores case, punctuation, and line breaks. A hyphen counts as a space.
- It removes the `[unintelligible]` tags and the speaker labels.
- It removes filler words such as "uh" and "um".
- It changes digits to words, for example "16" to "sixteen" and "40" to "forty".
- It changes the words "oh" and "o" to "zero", because speakers often say "oh" for the digit 0.

The main WER uses the `VESSEL` and `OTHER` turns, that is, all turns that are not from the Coast Guard. The Coast Guard audio in these recordings is recorded at the shore station and is much clearer than the radio audio from the vessels. Thus a WER on all turns makes a model look better than it is on the radio speech that the detector must catch. The scorer also gives the WER on all turns, to show this difference.

The model transcribes the full clip, so its output has no speaker labels. The scorer aligns the model output with the full reference. Each substitution and deletion counts for the speaker of the reference word. Each insertion counts for the speaker of the reference word that comes before it.

The references have no digits, so the digit rule applies only to the model output. A reference with digits is ambiguous, because the scorer cannot know that "16" was said as "one six".

## Scoring

`score.py` gives these metrics for each model:

| Metric | Definition |
|---|---|
| Recall, ship-side | The number of clips where the model output has a phrase from `phrases.txt` in words that align with `VESSEL` or `OTHER` turns. This is the main recall. |
| Recall, whole clip | The number of clips where the model output has a phrase from `phrases.txt` anywhere. The Coast Guard turns often repeat distress words ("vessel taking on water"), so this recall is too high. |
| Mayday, ship-side | Of the clips where "mayday" is spoken (`labels.tsv`), the number where the model output has "mayday" in ship-side words. |
| WER, ship-side | The pooled WER of the `VESSEL` and `OTHER` turns over all clips without `wer: exclude`. This is the main WER. |
| WER, all turns | The pooled WER of all turns over the same clips. |
| Median RTF | The median real-time factor over the clips: processing time divided by audio length. |
| Peak memory | The peak resident memory of the process that loads the model and transcribes all clips. |

A phrase matches a run of whole words in the normalized model output. Only "mayday" also matches with one letter different (with the same first letter, as in the flight matcher), or as two words that make "mayday" when joined ("may day"). The flight matcher allows one letter different for every keyword. That rule is for the flight detector (issue #147). In this comparison it would make "fire" match "five", which is in many position reports.

A model word gets the speaker of the reference word that it aligns with. An extra model word gets the speaker of the reference word before it. This is the same rule as for the WER.

`transcribe.py` cuts each clip into 10 s windows (`--window`), because the Parakeet models do not accept long audio, and because the memory of Parakeet 0.6B v2 grows with the window length. The EM has about 965 MiB free (MemAvailable 939 MiB to 970 MiB). The window length is set by this memory limit, not by the scores. `window_sweep.sh` records the scores for other window lengths. It uses one thread, as on the flight. The Zipformer models use `modified_beam_search`, as on the flight, and the Parakeet models use `greedy_search`. The real-time factor and the memory are from the machine that runs the script, not from the payload computer.

The flight binary uses sherpa-onnx 1.12.21. There is no Python package of that version for all platforms, so `requirements.txt` pins 1.13.8. The test of the flight binary itself is issue #148.

## Ground binary and EM runs

The EM package (`pretty-doomed/distress/`) runs the pretty-doomed binary, not `transcribe.py`. `run_binary.sh` runs the same binary source with the same configs and the same sherpa-onnx version (1.13.8) on the ground. Thus `results/binary-<model>` against `results/em-<model>` shows the effect of the EM hardware only, and `results/binary-<model>` against `results/<model>` shows the effect of the binary (its WAV reader and resampler) only.

The binary must use sherpa-onnx 1.13.5 or later. With the Parakeet models, sherpa-onnx 1.12.21 (the v8 version) to 1.13.4 gives an empty text for some windows. For example, the first two 30 s windows of the Star King clip give no text, and the WER of Parakeet 0.6B v2 goes from 0.32 to 0.59. The Zipformer models are not affected.

`results/emu-<model>` and `results/emu1g-<model>` are runs of the EM package on the SEPP emulator (ARM32 under QEMU, see `pretty-doomed/docs/TESTING.md`). `emu1g` has a 1 GB memory limit, the memory of the EM. All configs complete all 13 clips. The peak memory of Parakeet 0.6B v2 is 869 MiB with 10 s windows and 821 MiB with 5 s windows, with the memory of QEMU included, against 1401 MiB and 1307 MiB on arm64. Thus the 10 s config fits the EM. The WER and the recall on ARM32 are approximately the same as on arm64. The run times of the emulator are not the EM run times.

The free memory of the SEPP (MemAvailable at the start of a run) is 939 MiB to 970 MiB in 18 EM runs and 964 MiB to 968 MiB in 7 flight runs (`results/MEMORY.md`, from `mem_headroom.py`). MemTotal is 1003 MiB on both. With the emulator peak of a pre-release binary (869 MiB), the margin of Parakeet 0.6B v2 with 10 s windows is 70 MiB to 100 MiB, and with 5 s windows 118 MiB to 149 MiB. On all 13 clips, the EM peaks were 48 MiB to 61 MiB lower than the peaks of the same package on the SEPP emulator (QEMU included), so the emulator margins are conservative. On the EM, Parakeet 0.6B v2 with 10 s windows peaked at 803 MiB, and the lowest MemAvailable was 164 MiB.

`reports/emu/` and `reports/emu1g/` in the output directory are the reports of the two emulator runs:

```sh
.venv/bin/python report.py <toGround/distress-NNNNN> --label emu --free-from EM
```

`--free-from EM` uses the median free memory at the start of the past EM runs, measured by `mem_headroom.py` from their `resource.csv` files, because on the emulator `resource.csv` shows the Docker VM. For an EM run, omit `--free-from`: the report then uses MemAvailable at the start of the run, from its own `resource.csv`.

### EM runs

The EM runs are recorded as all the EM runs of the experiment: the report is a section of [`pretty-doomed/docs/changelog/RESULT.md`](../../pretty-doomed/docs/changelog/RESULT.md), and the data and the figures are in `pretty-doomed/docs/changelog/data/em-v8-distress-v1/<SMILE pack>/`. The data directory has the downlinked `distress-NNNNN/` directory, the systemd journal of the run (`journal.log`), the scored results (`results/`, with copies of the ground `binary-*` runs), and the figures `distress-NNNNN-*.png`. The report cards are in `distress-NNNNN/<model>/<clip>/report_card.png`.

To make the scores and the figures of an EM run (here the first run, `pack-flatsat-4023_1795030341`). The EM figures use `--theme tanagra`, the colors of the report PDFs. The themes are in `pretty-doomed/scripts/plots/plot_theme.py`:

```sh
P=../../pretty-doomed/docs/changelog/data/em-v8-distress-v1/pack-flatsat-4023_1795030341
mkdir -p $P/results && cp -r ../../pretty-doomed/docs/distress/results/binary-* $P/results/
python3 import_em.py $P/distress-00001 --label em --machine "EM (OPS-SAT PRETTY SEPP flatsat)" --results $P/results
python3 score.py --results $P/results
python3 report.py $P/distress-00001 --label em --results $P/results --out <scratch dir> --theme tanagra --figure-title "EM session of 2026-11-18"
for f in timeline-and-resource run_time peak_memory rtf accuracy; do cp "<scratch dir>/$f.png" "$P/distress-00001-${f//_/-}.png"; done
```

For the full runs on all 13 clips, each model ran in its own EM session. Each session keeps only the figure `distress-NNNNN-timeline-and-resource.png`. The comparative figures of all the models are in `em-v8-distress-v1/comparison/`. To make them, do these steps:

1. Import each session into one results directory.
2. Score the results directory.
3. Run `compare_em.py` on the run directories.

```sh
D=../../pretty-doomed/docs/changelog/data/em-v8-distress-v1; C=$D/comparison
mkdir -p $C/results && cp -r ../../pretty-doomed/docs/distress/results/binary-* $C/results/
for r in <run dirs>; do python3 import_em.py $r --label em --machine "EM (OPS-SAT PRETTY SEPP flatsat)" --results $C/results; done
python3 score.py --results $C/results
python3 compare_em.py <run dirs> --results $C/results --out $C --theme tanagra
```

The final report has transcript examples and a spectrogram example. `transcript_diff.py` prints a word diff of the EM transcripts against the reference, around the first "mayday". `plot_spectrogram.py` draws the spectrogram panel of a report card, with the on-board result of each STT window, read from the window bar of the on-board report card:

```sh
M=zipformer-small-int8,parakeet-110m-int8,parakeet-0.6b-v2-int8
python3 transcript_diff.py 53901-captain-billy-haver --results $C/results --models $M --before 4 --words 36
python3 transcript_diff.py 46250-star-king --results $C/results --models $M --before 4 --words 40
P=$D/pack-flatsat-4023_1796135467/distress-00001/parakeet-0.6b-v2-int8
python3 plot_spectrogram.py audio/53901-captain-billy-haver.wav $P/53901-captain-billy-haver/report_card.png \
    --window 10 --theme tanagra --title "53901-captain-billy-haver, Parakeet 0.6B v2 on the EM" \
    --out $C/spectrogram-53901-captain-billy-haver.png
```
