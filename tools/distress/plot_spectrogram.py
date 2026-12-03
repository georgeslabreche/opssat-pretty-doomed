#!/usr/bin/env python3
"""Spectrogram of a distress clip with the on-board STT window results (issue #142).

The figure is the spectrogram panel of the report card, drawn on the ground
with the colors of a plot theme. The spectrogram uses the settings of
pretty-doomed/src/report_card.cpp: a Hann window of 512 samples, 0 to 4 kHz,
and a range of 70 dB below the peak.

The on-board run does not write the result of each STT window to a file. The
report card shows it as the window bar under the spectrogram. This script
reads the window bar of the on-board report card, with the layout constants
of report_card.cpp, so that the windows in the figure are the on-board result.

Usage (from tools/distress):
  python3 plot_spectrogram.py audio/<clip>.wav <run_dir>/<model>/<clip>/report_card.png \\
      --window 10 --out <figure.png> [--theme tanagra]
"""

import argparse
import math
import os
import sys
import wave

import matplotlib

matplotlib.use("Agg")
import matplotlib.colors  # noqa: E402
import matplotlib.patches as mpatches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "pretty-doomed", "scripts", "plots"))
import plot_theme  # noqa: E402

# Layout of the window bar in report_card.cpp: card width W = 1200, margin M = 20,
# spectrogram x0 = M + 40 and width W - x0 - M, bar top = 124 + 230 + 10, bar height 22.
CARD_X0, CARD_W, CARD_BAR_Y, CARD_BAR_H = 60, 1120, 364, 22
CARD_EXACT, CARD_NEAR = (208, 59, 59), (236, 131, 90)

FFT_SIZE, MAX_HZ, RANGE_DB = 512, 4000.0, 70.0
MIN_TAIL_S = 0.5

# The window results are status colors: the same in all the themes, as on the card.
EXACT_COLOR, NEAR_COLOR = "#d03b3b", "#ec835a"


def read_wav(path):
    with wave.open(path, "rb") as w:
        rate, n, width, channels = w.getframerate(), w.getnframes(), w.getsampwidth(), w.getnchannels()
        if width != 2:
            raise SystemExit(f"{path}: 16-bit PCM only")
        data = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768.0
    if channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    return data, rate


def spectrogram(samples, rate, columns=1200):
    """Power in dB, one column per time step, 0 to MAX_HZ. As audio_spectrogram() in report_card.cpp."""
    bins = min(FFT_SIZE // 2, int(MAX_HZ * FFT_SIZE / rate))
    hann = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(FFT_SIZE) / (FFT_SIZE - 1))
    span = max(len(samples) - FFT_SIZE, 0)
    out = np.empty((bins, columns), dtype=np.float32)
    for c in range(columns):
        start = int(span * c / max(columns - 1, 1))
        frame = np.zeros(FFT_SIZE, dtype=np.float32)
        chunk = samples[start:start + FFT_SIZE]
        frame[:len(chunk)] = chunk
        spec = np.fft.rfft(frame * hann)[:bins]
        out[:, c] = 10 * np.log10(np.abs(spec) ** 2 + 1e-12)
    return out


def card_windows(card_path, audio_s, window_s):
    """Return "exact", "near", or None for each STT window, read from the window bar of the card."""
    img = Image.open(card_path).convert("RGB")
    result = []
    # As stt_windows() in transcriber.cpp: a tail shorter than 0.5 s is not a window.
    count = math.ceil(audio_s / window_s)
    if count > 1 and audio_s - (count - 1) * window_s < MIN_TAIL_S:
        count -= 1
    for i in range(count):
        t0, t1 = i * window_s, min((i + 1) * window_s, audio_s)
        x = CARD_X0 + int(CARD_W * (t0 + t1) / 2 / audio_s)
        pixel = img.getpixel((x, CARD_BAR_Y + CARD_BAR_H // 2))
        result.append("exact" if pixel == CARD_EXACT else "near" if pixel == CARD_NEAR else None)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("wav", help="16 kHz clip, as in tools/distress/audio/")
    parser.add_argument("card", help="report_card.png of the on-board run")
    parser.add_argument("--window", type=float, required=True, help="STT window of the run, in seconds")
    parser.add_argument("--title", help="figure title (default: the clip name)")
    parser.add_argument("--out", required=True, help="PNG to write")
    parser.add_argument("--theme", default="default", choices=plot_theme.NAMES,
                        help="color theme (pretty-doomed/scripts/plots/plot_theme.py, default: default)")
    args = parser.parse_args()

    theme = plot_theme.get(args.theme)
    samples, rate = read_wav(args.wav)
    audio_s = len(samples) / rate
    spec = spectrogram(samples, rate)
    windows = card_windows(args.card, audio_s, args.window)

    fig, (ax, ax_win) = plt.subplots(2, 1, figsize=(9, 3.6), sharex=True, facecolor=theme["surface"],
                                     gridspec_kw={"height_ratios": [5, 0.6], "hspace": 0.08})
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("ramp", theme["ramp"])
    top = spec.max()
    ax.imshow(spec, origin="lower", aspect="auto", cmap=cmap, vmin=top - RANGE_DB, vmax=top,
              extent=(0, audio_s, 0, MAX_HZ / 1000), interpolation="antialiased")
    ax.set_ylabel("kHz", color=theme["ink_2"], fontsize=8)
    ax.tick_params(colors=theme["ink_2"], labelsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_title(args.title or os.path.splitext(os.path.basename(args.wav))[0], loc="left", fontsize=10,
                 color=theme["ink"])

    ax_win.set_facecolor(theme["surface"])
    for i, hit in enumerate(windows):
        t0, t1 = i * args.window, min((i + 1) * args.window, audio_s)
        color = EXACT_COLOR if hit == "exact" else NEAR_COLOR if hit == "near" else theme["grid"]
        ax_win.add_patch(mpatches.Rectangle((t0, 0), t1 - t0, 1, facecolor=color, edgecolor=theme["surface"],
                                            linewidth=2))
        if i:
            ax.axvline(t0, color=theme["grid"], linewidth=0.6, linestyle=(0, (2, 2)))
    ax_win.set_ylim(0, 1)
    ax_win.set_yticks([])
    for side in ("top", "right", "left"):
        ax_win.spines[side].set_visible(False)
    ax_win.tick_params(colors=theme["ink_2"], labelsize=8)
    ax_win.set_xlim(0, audio_s)
    ax_win.set_xlabel(f"Time (s). One box per {args.window:g} s STT window.", color=theme["ink_2"], fontsize=8)
    # The legend lists only the window results that the clip has.
    handles = [mpatches.Patch(color=color, label=label) for hit, color, label in (
        ("exact", EXACT_COLOR, "Distress phrase"), ("near", NEAR_COLOR, "Near match only"),
        (None, theme["grid"], "No match")) if hit in windows]
    ax_win.legend(handles=handles, loc="upper right", bbox_to_anchor=(1.0, -1.6), ncol=3, fontsize=7, frameon=False)
    fig.savefig(args.out, dpi=150, bbox_inches="tight", facecolor=theme["surface"])
    hits = [i for i, h in enumerate(windows) if h]
    print(f"{args.out}: {len(windows)} windows, marked: {hits}")


if __name__ == "__main__":
    main()
