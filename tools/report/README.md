# Report PDFs

`build_pdf.py` renders a Markdown report of the experiment as a PDF with the Tanagra Space template. The cover has the Tanagra Space mark, the ESA logo, and the OPS-SAT PRETTY mission patch. The body has a running header with the mark, DejaVu Sans, gold subheadings, and tables with a yellow header row. A "Purpose" section becomes the "About this report" note box.

## Usage

The build needs Python 3 with `markdown` and `weasyprint`.

```sh
python3 build_pdf.py <report.md> <report.pdf>
```

The Markdown file starts with front matter. When the title ends with "ESA's OPS-SAT PRETTY", the cover sets it on its own line, in the accent color.

```yaml
---
title: "On-Board Distress Call Detection on ESA's OPS-SAT PRETTY"
subtitle: "EM test report. Comparison of three speech-to-text models in five configurations."
date: "EM sessions of 2026-11-25 to 2026-12-02"
---
```

Image paths are relative to the Markdown file. The PDF embeds the images, the brand marks, and the fonts. To match the figures to the PDF, make them with `--theme tanagra` (`plot_resource.py`, `tools/distress/report.py`, and `tools/distress/compare_em.py`).

## Reports

| Source | PDF |
|---|---|
| `pretty-doomed/docs/changelog/data/em-v8-distress-v1/pack-flatsat-4023_1795030341/REPORT.md` | `OPS-SAT-PRETTY-DISTRESS-EM-TEST-1.pdf`, in the same directory. |
| `pretty-doomed/docs/changelog/data/em-v8-distress-v1/comparison/REPORT.md` | `OPS-SAT-PRETTY-DISTRESS-EM-COMPARISON.pdf`, in the same directory. |

## Assets

| File | Source |
|---|---|
| `assets/tanagra_mark_dark.svg` | The Tanagra Space mark, charcoal on transparent. Tanagra Space brand assets, `Artboard Copy 8.svg`. |
| `assets/tanagra_mark_light.svg` | The Tanagra Space mark, white on transparent. Tanagra Space brand assets, `Artboard Copy 9.svg`. |
| `assets/esa_logo_white.png` | The ESA logo in white, trimmed to its content. |
| `assets/pretty_patch.png` | The OPS-SAT PRETTY mission patch from opssat.esa.int (`/pretty/pretty_mission_patch.png`), trimmed to the circle at 600 px. |
| `assets/pretty_patch_cover.png` | `pretty_patch.png` with a new anti-aliased edge 2.5 px inside the circle. The cover uses it, because the edge of the original has a grey fringe on the charcoal ground. |
| `assets/fonts/` | DejaVu Sans and DejaVu Sans Mono. The license is in `assets/fonts/LICENSE_DEJAVU`. |
