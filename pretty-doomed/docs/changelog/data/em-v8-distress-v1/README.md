# EM Runs of v8-distress-v1

This directory has the data of the distress EM sessions. One subdirectory has the data of one SMILE pack.

**Final report**: [`comparison/OPS-SAT-PRETTY-DISTRESS-EM-COMPARISON.pdf`](comparison/OPS-SAT-PRETTY-DISTRESS-EM-COMPARISON.pdf). It compares the five configurations on all 13 clips, with transcript examples and a spectrogram example. Its source is [`comparison/REPORT.md`](comparison/REPORT.md).

The report of each session is in [RESULT.md](../../RESULT.md), section "Distress v1 Verification".

| Pack | Session | Date (UTC) | Models | Clips | Run directory |
|---|---|---|---|---|---|
| [`pack-flatsat-4023_1795030341`](pack-flatsat-4023_1795030341/) | 1 | 2026-11-18 | All five | 2, the shortest | `distress-00001` |
| [`pack-flatsat-4023_1795593207`](pack-flatsat-4023_1795593207/) | 2, chunk 1 | 2026-11-25 | `zipformer-small-int8` | 13 | `distress-00001` |
| [`pack-flatsat-4023_1796119215`](pack-flatsat-4023_1796119215/) | 3, chunk 2 | 2026-12-01 | `parakeet-110m-int8` | 13 | `distress-00001` |
| [`pack-flatsat-4023_1796124482`](pack-flatsat-4023_1796124482/) | 4, chunk 3 | 2026-12-01 | `parakeet-0.6b-v2-int8-t2` | 13 | `distress-00002` |
| [`pack-flatsat-4023_1796135467`](pack-flatsat-4023_1796135467/) | 5, chunk 4 | 2026-12-01 | `parakeet-0.6b-v2-int8` | 13 | `distress-00001` |
| [`pack-flatsat-4023_1796207271`](pack-flatsat-4023_1796207271/) | 6, chunk 5 | 2026-12-02 | `parakeet-0.6b-v2-int8-w5` | 13 | `distress-00001` |

Session 1 runs the shipped `run.cfg`, to measure the execution times on the EM. Sessions 2 to 6 run one configuration each on all 13 clips. A patch with only `run.cfg` selects the configuration of each chunk.

## Content of a Pack Directory

- `distress-NNNNN/`: the downlinked run directory. It has the manifest, the resource data, the summary, and one subdirectory per model with the log, the timing, the transcripts, and the report cards.
- `journal.log`: the systemd journal of the run.
- `results/`: the scores of `tools/distress/score.py`. The `em-*` directories are the EM transcripts. The `binary-*` directories are copies of the ground runs, for the comparison.
- `distress-NNNNN-timeline-and-resource.png`: the thread timeline, the per-core CPU, and the memory of the run.

Session 1 also has the figures `distress-00001-run-time.png`, `distress-00001-peak-memory.png`, `distress-00001-rtf.png`, and `distress-00001-accuracy.png`, and the session report `REPORT.md` with its PDF `OPS-SAT-PRETTY-DISTRESS-EM-TEST-1.pdf`. These figures show the two clips of session 1 only. The comparison does not include them.

## Notes

- Pack `1796124482` has the run directory `distress-00002`. The first start, at 10:05:49 UTC, wrote only `distress-00001/manifest.txt` and did not continue. This directory keeps that manifest. The EM clock stepped back approximately 60 s during the complete run. `tools/distress/report.py` adds the step back to the run time.
- In session 6, the on-board detection gives 13 of 13 clips. On `34749-imagination`, the detection is an approximate match of "SO" to the command SOS, and not a distress phrase.

## Comparison

[`comparison/`](comparison/) has the figures of all five configurations on all 13 clips, sessions 2 to 6. `tools/distress/compare_em.py` makes the figures. `comparison/results/` has the scores of all five EM runs and of the ground runs. `comparison/REPORT.md` is the source of the final report, and `OPS-SAT-PRETTY-DISTRESS-EM-COMPARISON.pdf` is the final report in PDF. `tools/report/build_pdf.py` makes the PDFs.

- `peak_memory.png`: the peak memory of each model.
- `run_time.png`: the run time of each model.
- `rtf.png`: the real-time factor of each clip, per model.
- `accuracy.png`: the ship-side WER and recall of each model, on the EM and on the ground.
- `spectrogram-53901-captain-billy-haver.png`: the spectrogram of one clip with the on-board result of each STT window. `tools/distress/plot_spectrogram.py` makes it.
