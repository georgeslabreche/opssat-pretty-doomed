"""Color themes of the plot scripts.

plot_resource.py, tools/distress/report.py, and tools/distress/compare_em.py
take the theme name with --theme. The default theme keeps the colors of the
past figures. The tanagra theme matches the Tanagra Space report PDFs
(tools/report/build_pdf.py): charcoal ink, a white surface, and the report gold.

The data colors of each theme pass the checks of the dataviz palette
validator on their surface: lightness band, chroma floor, CVD separation,
normal-vision separation, and contrast. Charcoal is a neutral, so it is for
text, axes, and lines with a label, not for a categorical slot.

A theme can replace the phase colors of the thread timeline ("phases"). The
phases that it does not name keep the colors of plot_resource.py.
"""

import matplotlib

THEMES = {
    "default": {
        "series": ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"],
        "surface": "#fcfcfb",
        "ink": "#0b0b0b",
        "ink_2": "#52514e",
        "grid": "#e4e3df",
        # plot_resource.py: CPU0, CPU1, system memory, and process memory.
        "cpu": ("#E74C3C", "#F39C12"),
        "mem": "#8B0000",
        "proc": "#1b9e77",
        # Spectrogram ramp, quiet to loud: the ramp of the report card.
        "ramp": ["#1a1a19", "#104281", "#2a78d6", "#1baf7a", "#eda100", "#fcfcfb"],
        "phases": {},
        "rc": {},
    },
    "tanagra": {
        # Report gold, then a slate blue. Validated on #ffffff.
        "series": ["#b58a00", "#2b5fa0"],
        "surface": "#ffffff",
        "ink": "#2d2d2d",
        "ink_2": "#5f5a53",
        "grid": "#e8e4dc",
        "cpu": ("#2b5fa0", "#b58a00"),
        "mem": "#2d2d2d",
        "proc": "#b58a00",
        # Spectrogram ramp, quiet to loud: one hue, light to dark, on the white page.
        "ramp": ["#ffffff", "#f5e6b8", "#d9a91a", "#8a6600", "#2d2d2d"],
        # Phase colors of the distress runs, in the legend order. Validated on
        # #ffffff with all the pairs. The other phases keep the default colors.
        "phases": {
            "STT Model Load": "#b58a00",
            "Resample": "#1f8a70",
            "STT Inference": "#2b5fa0",
            "Detection": "#a5532e",
            "Report Card": "#6a8fd8",
        },
        "rc": {
            "font.family": "DejaVu Sans",
            "text.color": "#2d2d2d",
            "axes.labelcolor": "#2d2d2d",
            "axes.edgecolor": "#c9c4bb",
            "axes.titlecolor": "#2d2d2d",
            "xtick.color": "#5f5a53",
            "ytick.color": "#5f5a53",
            "figure.facecolor": "#ffffff",
            "axes.facecolor": "#ffffff",
            "savefig.facecolor": "#ffffff",
            "legend.edgecolor": "#e8e4dc",
        },
    },
}

NAMES = sorted(THEMES)


def get(name):
    """Return the theme and set its matplotlib defaults."""
    if name not in THEMES:
        raise SystemExit(f"unknown theme {name!r}, use one of: {', '.join(NAMES)}")
    theme = THEMES[name]
    matplotlib.rcParams.update(theme["rc"])
    return theme
