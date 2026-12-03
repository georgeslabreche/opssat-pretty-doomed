#!/usr/bin/env python3
"""Render a Markdown report of the experiment as a Tanagra Space PDF.

The Markdown file is the source. Its front matter gives the cover. When the
title ends with "ESA's OPS-SAT PRETTY", the cover sets it on its own line:

    ---
    title: "On-Board Distress Call Detection on ESA's OPS-SAT PRETTY"
    subtitle: "EM test report. Comparison of five models."
    date: "EM sessions of 2026-11-25 to 2026-12-02"
    ---

The body starts at the first "## " section. A "## Purpose" section becomes the
"About this report" note box. Image paths are relative to the Markdown file.

The look follows the Tanagra Space experiment reports: a charcoal cover, a
hairline running header with the mark, DejaVu Sans, gold subheadings, and
tables with a yellow header row. The cover also has the ESA logo and the
OPS-SAT PRETTY mission patch. All the brand marks and the fonts are in
assets/ and are embedded, so the PDF needs no other file.

Usage:
    python3 build_pdf.py <report.md> <report.pdf>
"""
import argparse
import base64
import re
from pathlib import Path

import markdown
from weasyprint import HTML

ASSETS = Path(__file__).resolve().parent / 'assets'
MARK_DARK = ASSETS / 'tanagra_mark_dark.svg'
MARK_LIGHT = ASSETS / 'tanagra_mark_light.svg'
ESA_LOGO = ASSETS / 'esa_logo_white.png'
PRETTY_PATCH = ASSETS / 'pretty_patch_cover.png'  # clean edge, for the charcoal cover
FONTS = ASSETS / 'fonts'

CODE = 'exp4023'
CONTACT = ('Tanagra Space', 'Georges Labrèche', 'georges@tanagraspace.com')
MISSION = "ESA's OPS-SAT PRETTY"

ACCENT, INK = '#ffcb24', '#2d2d2d'
MUTED, GOLD_INK, CREAM = '#8c867e', '#b58a00', '#f7f4ee'


def data_uri(path: Path, mime: str) -> str:
    return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode()


def font_faces() -> str:
    faces = []
    for family, name, weight, style in (
        ('DejaVu Sans', 'DejaVuSans.ttf', 'normal', 'normal'),
        ('DejaVu Sans', 'DejaVuSans-Bold.ttf', 'bold', 'normal'),
        ('DejaVu Sans', 'DejaVuSans-Oblique.ttf', 'normal', 'italic'),
        ('DejaVu Sans Mono', 'DejaVuSansMono.ttf', 'normal', 'normal'),
    ):
        faces.append(f"@font-face {{ font-family: '{family}'; font-weight: {weight}; font-style: {style}; "
                     f"src: url('{data_uri(FONTS / name, 'font/ttf')}'); }}")
    return '\n'.join(faces)


def split_source(text: str, name: str) -> tuple[dict[str, str], str]:
    """Return the front matter and the body Markdown."""
    match = re.match(r'---\n(.*?)\n---\n', text, re.S)
    if not match:
        raise SystemExit(f'no front matter in {name}')
    meta = {k: v.strip().strip('"') for k, v in re.findall(r'^(\w+):\s*(.+)$', match.group(1), re.M)}
    for key in ('title', 'subtitle', 'date'):
        if key not in meta:
            raise SystemExit(f'"{key}" missing from the front matter of {name}')
    body = text[match.end():]
    start = body.find('## ')
    if start == -1:
        raise SystemExit(f'no "## " section in {name}')
    return meta, body[start:]


def cover_title(title: str) -> str:
    """The cover title, with the mission name on its own line in the accent color when the title ends with it."""
    if title.endswith(MISSION):
        return f'{title[:-len(MISSION)].rstrip()}<br><span>{MISSION}</span>'
    return title


def purpose_as_note(body: str) -> str:
    """Set the Purpose section as the note box that opens the report."""
    match = re.search(r'<h2>Purpose</h2>\s*(.*?)(?=<h2>)', body, re.S)
    if not match:
        return body
    note = f'<aside class="note"><h4>About this report</h4>{match.group(1)}</aside>\n'
    return body[:match.start()] + note + body[match.end():]


UNIT = re.compile(r'(\d) (MiB|MB|GB|kB|KB|min|ms|s|h|kHz|Hz|dB|%)(?![\w-])')


def keep_units(body: str) -> str:
    """Keep a number and its unit on the same line, as in "27 MB" or "23.7 min"."""
    return UNIT.sub(r'\1&nbsp;\2', body)


def figures(body: str) -> str:
    """Set each image paragraph as a figure that does not break across pages."""
    return re.sub(r'<p>(<img [^>]+>)</p>', r'<figure>\1</figure>', body)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('source', type=Path, help='Markdown report')
    parser.add_argument('output', type=Path, help='PDF to write')
    args = parser.parse_args()

    for asset in (MARK_DARK, MARK_LIGHT, ESA_LOGO, PRETTY_PATCH, FONTS):
        if not asset.exists():
            raise SystemExit(f'asset missing: {asset}')
    meta, body_md = split_source(args.source.read_text(encoding='utf-8'), args.source.name)
    body = markdown.markdown(body_md, extensions=['tables', 'sane_lists'])
    body = keep_units(figures(purpose_as_note(body)))
    dark = data_uri(MARK_DARK, 'image/svg+xml')
    light = data_uri(MARK_LIGHT, 'image/svg+xml')
    esa = data_uri(ESA_LOGO, 'image/png')
    patch = data_uri(PRETTY_PATCH, 'image/png')
    contact = '<br>'.join(CONTACT)

    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{meta['title']}</title><meta name="author" content="{CONTACT[1]}">
<style>{font_faces()}{STYLE}</style></head><body>
<section class="cover">
  <div class="cover-brand"><img src="{light}" alt=""><span>Tanagra Space</span></div>
  <div class="cover-partners"><img class="esa" src="{esa}" alt="ESA"><img class="patch" src="{patch}" alt="OPS-SAT PRETTY"></div>
  <div class="cover-rule"></div>
  <div class="cover-code">{CODE}</div>
  <h1 class="cover-title">{cover_title(meta['title'])}</h1>
  <div class="cover-accent"></div>
  <div class="cover-kind">{meta['subtitle']}</div>
  <div class="cover-foot">
    <div class="cover-credit">{meta['date']}</div>
    <div class="cover-contact">{contact}</div>
  </div>
</section>
<header class="running"><img src="{dark}" alt=""><span>Tanagra Space</span></header>
<main>{body}</main>
</body></html>"""

    HTML(string=doc, base_url=str(args.source.resolve().parent) + '/').write_pdf(str(args.output))
    print(f'wrote {args.output}')
    return 0


STYLE = f"""
@page {{
  size: A4;
  margin: 30mm 20mm 22mm;
  @top-left {{
    content: element(running); vertical-align: bottom; padding-bottom: 5.5mm;
    border-bottom: 0.4pt solid #dcdcdc;
  }}
  @top-right {{
    content: "{CODE}";
    font-family: 'DejaVu Sans Mono', monospace; font-size: 7.8pt; color: {MUTED};
    vertical-align: bottom; padding-bottom: 5.5mm;
    border-bottom: 0.4pt solid #dcdcdc;
  }}
  @bottom-right {{
    content: counter(page);
    font-family: 'DejaVu Sans', sans-serif; font-size: 8pt; color: {MUTED};
    vertical-align: top; padding-top: 6mm;
  }}
}}
@page :first {{
  margin: 0;
  background: {INK};
  @top-left {{ content: none; border: none; }}
  @top-right {{ content: none; border: none; }}
  @bottom-right {{ content: none; }}
}}

body {{
  margin: 0;
  font-family: 'DejaVu Sans', sans-serif;
  font-size: 9.3pt; line-height: 1.7; color: {INK};
  hyphens: none;
}}

.cover {{ height: 297mm; position: relative; page-break-after: always; color: {CREAM}; }}
.cover > * {{ position: absolute; }}
.cover-brand {{ left: 24mm; top: 37mm; display: flex; align-items: center; gap: 2.6mm; }}
.cover-brand img {{ height: 10.5mm; }}
.cover-brand span {{ font-size: 13pt; white-space: nowrap; }}
.cover-partners {{ right: 24mm; top: 33mm; display: flex; align-items: center; gap: 6mm; }}
.cover-partners img.esa {{ height: 9mm; }}
.cover-partners img.patch {{ height: 19mm; }}
.cover-rule {{ left: 24mm; right: 24mm; top: 59.4mm; border-top: 0.5pt solid #4a4a4a; }}
.cover-code {{ left: 24mm; top: 87mm; font-family: 'DejaVu Sans Mono', monospace; font-size: 13pt; color: {ACCENT}; }}
h1.cover-title {{
  left: 24mm; right: 34mm; top: 106.9mm; margin: 0;
  font-size: 26pt; line-height: 1.24; font-weight: bold;
}}
h1.cover-title span {{ color: {ACCENT}; }}
.cover-accent {{ left: 24mm; top: 203.8mm; width: 27.3mm; height: 1.13mm; background: {ACCENT}; }}
.cover-kind {{ left: 24mm; right: 34mm; top: 216mm; font-size: 12.5pt; line-height: 1.4; }}
.cover-foot {{
  left: 24mm; right: 24mm; top: 245mm;
  border-top: 0.5pt solid #4a4a4a; padding-top: 6mm;
  display: flex; justify-content: space-between; line-height: 1.7;
}}
.cover-credit {{ font-size: 8.6pt; color: {MUTED}; }}
.cover-contact {{ font-size: 9pt; text-align: right; }}

header.running {{ position: running(running); display: flex; align-items: center; gap: 1.6mm; }}
header.running img {{ height: 5.9mm; }}
header.running span {{ font-size: 7.5pt; white-space: nowrap; }}

h2 {{
  font-size: 17pt; font-weight: bold; line-height: 1.3;
  margin: 10mm 0 6mm; page-break-after: avoid;
}}
h2::after {{ content: ""; display: block; width: 13mm; height: 1.1mm; background: {ACCENT}; margin-top: 2mm; }}
main > :first-child, main > aside + h2 {{ margin-top: 0; }}
h3 {{ font-size: 10.5pt; font-weight: bold; color: {GOLD_INK}; margin: 6mm 0 2mm; page-break-after: avoid; }}
p {{ margin: 0 0 3mm; text-align: justify; }}
ul, ol {{ margin: 0 0 3mm; padding-left: 6mm; }}
li {{ margin-bottom: 1mm; text-align: justify; }}
/* A list that follows a heading stays in one piece, so a heading never has one item alone at the foot of a page. */
h2 + ul, h2 + ol, h3 + ul, h3 + ol {{ page-break-inside: avoid; }}
li {{ page-break-inside: avoid; }}
li::marker {{ color: {GOLD_INK}; }}
a {{ color: {GOLD_INK}; text-decoration: none; }}
code {{ font-family: 'DejaVu Sans Mono', monospace; font-size: 0.9em; }}

aside.note {{
  background: #fbf7ec; border: 0.7pt solid #ead9ae; border-left: 1.7mm solid {ACCENT};
  padding: 4mm 6mm 2mm; margin: 0 0 9mm; font-size: 8.4pt; line-height: 1.7;
}}
aside.note h4 {{ margin: 0 0 2mm; font-size: 8.8pt; color: {GOLD_INK}; }}

table {{
  width: 100%; border-collapse: collapse; margin: 3mm 0 6mm;
  font-size: 7.6pt; line-height: 1.4; border: 0.7pt solid {INK};
}}
table, tr {{ page-break-inside: avoid; }}
th {{ background: {ACCENT}; text-align: left; font-weight: bold; padding: 1.3mm 1.6mm; border-bottom: 0.7pt solid {INK}; }}
td {{ padding: 1.3mm 1.6mm; border-top: 0.5pt solid #c9c4bb; vertical-align: top; }}
td img {{ width: 100%; }}

figure {{ margin: 4mm 0 6mm; page-break-inside: avoid; }}
div.diff {{ page-break-inside: avoid; margin-bottom: 3mm; }}
div.diff p {{ margin-bottom: 1.5mm; }}
p.transcript {{ text-align: left; font-size: 8.4pt; line-height: 1.75; background: #fbf9f4; border-left: 1mm solid #e8e4dc; padding: 2mm 3mm; }}
p.transcript b {{ color: {MUTED}; font-size: 7.4pt; }}
del {{ color: #a33030; text-decoration: line-through; }}
ins {{ color: #1f6f5a; text-decoration: underline; }}
figure img {{ width: 100%; }}
"""


if __name__ == '__main__':
    raise SystemExit(main())
