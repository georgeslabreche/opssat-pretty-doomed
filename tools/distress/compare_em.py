#!/usr/bin/env python3
"""Comparative figures of the distress EM runs, one model per run (issue #142).

The EM runs the models in chunks: one run directory (toGround/distress-NNNNN/)
per model. This script reads all the run directories and the scores of
score.py, and writes one figure of each type with all the models:

  peak_memory.png   peak memory (VmHWM) of each model, and the lowest free memory at the start of the runs
  run_time.png      run time of each model: model load, transcription, and the rest
  rtf.png           real-time factor of each clip, per model
  accuracy.png      ship-side WER and recall per model, the EM and the ground binary

Usage (from tools/distress), after import_em.py of each run into one results
directory and score.py on that directory:
  python3 compare_em.py <run_dir> [<run_dir> ...] --results <dir> --out <dir> [--theme tanagra]
"""

import argparse
import os

import report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dirs", nargs="+", help="toGround/distress-NNNNN directories, in the order of the figures")
    parser.add_argument("--label", default="em", help="label of the runs in results/ (as in import_em.py, default: em)")
    parser.add_argument("--ground-label", default="binary", help="label of the ground baseline (default: binary)")
    parser.add_argument("--results", required=True, help="results directory with per_clip.tsv of score.py")
    parser.add_argument("--out", required=True, help="output directory")
    parser.add_argument("--theme", default="default", choices=report.plot_theme.NAMES,
                        help="color theme of the figures (pretty-doomed/scripts/plots/plot_theme.py, default: default)")
    args = parser.parse_args()
    report.set_theme(args.theme)

    os.makedirs(args.out, exist_ok=True)
    configs, free_at_start = {}, []
    for run_dir in args.run_dirs:
        _, res, run_configs = report.read_run(run_dir)
        free_at_start.append(res["idle_avail"])
        for name, c in run_configs.items():
            if name in configs:
                raise SystemExit(f"Model {name} is in more than one run directory.")
            configs[name] = c
    free_ref = (min(free_at_start), "lowest MemAvailable at start")

    report.plot_peak_memory(configs, free_ref, os.path.join(args.out, "peak_memory.png"))
    report.plot_run_time(configs, os.path.join(args.out, "run_time.png"))
    report.plot_rtf(configs, os.path.join(args.out, "rtf.png"))

    per_clip = report.read_tsv(os.path.join(args.results, "per_clip.tsv"))
    clips = {x["clip"] for c in configs.values() for x in c["clips"]}
    rows = []
    for name in configs:
        run = report.subset_scores(per_clip, f"{args.label}-{name}", clips)
        ground = report.subset_scores(per_clip, f"{args.ground_label}-{name}", clips)
        rows.append({"config": name, "wer": (run["wer"], ground["wer"]), "recall": (run["recall"], ground["recall"])})
    report.plot_accuracy(rows, args.label, args.ground_label, len(clips), os.path.join(args.out, "accuracy.png"),
                         title="Accuracy: the EM and the ground binary")
    print(f"Figures: {args.out}")


if __name__ == "__main__":
    main()
