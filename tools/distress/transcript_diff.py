#!/usr/bin/env python3
"""Word diff of model transcripts against the reference transcript (issue #142).

Prints a Markdown excerpt for a report: the reference words with their
speakers, then the transcript of each model, aligned to the reference with
scoring.align(), the alignment of the WER. A wrong word is shown as
<del>reference</del> <ins>model</ins>, a missing word as <del>reference</del>,
and an extra word as <ins>model</ins>. The words are normalized as for the
WER: lower case, no punctuation, and digits as words. The label of each model
also gives the "mayday" words of the reference excerpt that the model wrote.

The excerpt starts some words before the first "mayday" of the reference.

Usage (from tools/distress):
  python3 transcript_diff.py <clip> --results <results dir> --label em \\
      --models zipformer-small-int8,parakeet-110m-int8,parakeet-0.6b-v2-int8 [--before 10 --words 60]
"""

import argparse
import html
import os

import scoring

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {
    "zipformer-small-int8": "Zipformer small",
    "parakeet-110m-int8": "Parakeet 110M",
    "parakeet-0.6b-v2-int8": "Parakeet 0.6B v2",
    "parakeet-0.6b-v2-int8-w5": "Parakeet 0.6B v2, 5 s windows",
    "parakeet-0.6b-v2-int8-t2": "Parakeet 0.6B v2, two threads",
}


def excerpt_ops(ops, start, end):
    """The ops of the reference words start to end - 1, with the insertions between them."""
    out, inside = [], False
    for op in ops:
        i = op[1]
        if i is not None:
            inside = start <= i < end
            if i >= end:
                break
        if inside:
            out.append(op)
    return out


def render(ops, ref, hyp):
    words, errors = [], 0
    for op, i, j in ops:
        if op == "match":
            words.append(html.escape(ref[i]))
            continue
        errors += 1
        if op == "sub":
            words.append(f"<del>{html.escape(ref[i])}</del> <ins>{html.escape(hyp[j])}</ins>")
        elif op == "del":
            words.append(f"<del>{html.escape(ref[i])}</del>")
        else:
            words.append(f"<ins>{html.escape(hyp[j])}</ins>")
    return " ".join(words), errors


def block(name, detail, text):
    """One label and its words, in a div that the PDF keeps on one page."""
    return f'<div class="diff"><p><strong>{name}</strong> ({detail}):</p><p class="transcript">{text}</p></div>\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("clip", help="clip name, for example 53901-captain-billy-haver")
    parser.add_argument("--results", required=True, help="results directory with <label>-<model>/<clip>.txt")
    parser.add_argument("--label", default="em", help="label of the runs in the results directory (default: em)")
    parser.add_argument("--models", required=True, help="comma-separated models, in the order of the excerpt")
    parser.add_argument("--before", type=int, default=10, help="reference words before the first mayday (default: 10)")
    parser.add_argument("--words", type=int, default=60, help="reference words in the excerpt (default: 60)")
    args = parser.parse_args()

    ref = scoring.parse_reference(os.path.join(HERE, "reference", f"{args.clip}.txt"))
    first = ref.words.index(scoring.MAYDAY) if scoring.MAYDAY in ref.words else 0
    start = max(first - args.before, 0)
    end = min(start + args.words, len(ref.words))

    lines, speaker = [], None
    for i in range(start, end):
        if ref.speakers[i] != speaker:
            speaker = ref.speakers[i]
            lines.append(f"<b>{speaker}:</b>")
        lines.append(html.escape(ref.words[i]))
    print(block("Reference", f"words {start + 1} to {end} of {len(ref.words)}", " ".join(lines)))

    maydays = ref.words[start:end].count(scoring.MAYDAY)
    for model in args.models.split(","):
        path = os.path.join(args.results, f"{args.label}-{model}", f"{args.clip}.txt")
        with open(path, encoding="utf-8") as f:
            hyp = scoring.normalize(f.read())
        ops = excerpt_ops(scoring.align(ref.words, hyp), start, end)
        text, errors = render(ops, ref.words, hyp)
        found = sum(1 for op, i, _ in ops if op == "match" and ref.words[i] == scoring.MAYDAY)
        noun = "mayday" if maydays == 1 else "maydays"
        detail = f"{errors} errors in {end - start} reference words, {found}/{maydays} {noun} found"
        print(block(NAMES.get(model, model), detail, text))


if __name__ == "__main__":
    main()
