"""Build a short, MarinOS-styled, tagged PDF brief from Markdown.

Standard library only, plus Google Chrome (headless) to print the PDF.
Styling follows marin-ui (fonts, palette, gold title border) and
marin-digital-standards (brand, typography, document accessibility).

Usage:
    python3 build_brief.py brief.md brief.pdf --ui /path/to/marin-ui [--html out.html]

--ui is a checkout of github.com/marincountygov/marin-ui. The script uses
vendor/fonts (Open Sans, Jost). No County logo or seal: a briefing note is not
an official County document. The Word file (build_docx.py) is the default
deliverable; use this PDF only when a fixed copy is asked for.

Markdown supported
  Front matter: title, short_description, prepared_for, prepared_by, date,
  status, version.
  '#' (title, shown in the cover block), '##', '###', paragraphs, '-' lists,
  '1.' lists, pipe tables, '> ' callout box, **bold**, bare https:// links.

Diagrams (fenced blocks; each becomes an accessible inline SVG figure)
  ```steps Title of the figure
  Heading one | Short text for step one
  Heading two | Short text for step two
  ```
  ```cards Title of the figure
  Heading | Short text
  Heading | Short text
  ```
  ```allow Title of the figure
  + Something that is allowed
  - Something that is not allowed
  ```
Keep diagram text short: a heading of 1 to 4 words and 20 words or fewer of text.
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import tempfile

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "chromium", "chrome",
]

BLUE, GOLD, GREEN, RED = "#0777cf", "#e5b53b", "#73784a", "#b45340"
TEXT, MUTED, BORDER, TINT = "#1f1f1f", "#4b5563", "#d8dee4", "#f5f9fd"
W = 660  # usable page width in CSS px at the margins below


def esc(s):
    return html.escape(s, quote=False)


def wrap(text, max_chars):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def svg_text(lines, x, y, size, weight=400, family="Open Sans", fill=TEXT, lh=1.35):
    out = []
    for i, line in enumerate(lines):
        out.append(f'<text x="{x}" y="{y + i * size * lh:.1f}" font-family="{family}, Arial, sans-serif" '
                   f'font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(line)}</text>')
    return "".join(out)


def figure(title, svg_body, height, summary):
    label = esc(f"{title}. {summary}")
    return (f'<figure class="viz"><svg viewBox="0 0 {W} {height}" width="100%" role="img" aria-label="{label}" '
            f'xmlns="http://www.w3.org/2000/svg">{svg_body}</svg>'
            f'<figcaption>{esc(title)}</figcaption></figure>')


def parse_items(body):
    items = []
    for line in body.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        head, _, rest = line.partition("|")
        items.append((head.strip(), rest.strip()))
    return items


def viz_steps(title, body):
    items = parse_items(body)
    n = len(items)
    gap = 30
    bw = (W - gap * (n - 1)) / n
    chars = max(10, int(bw / 6.6))
    bodies = [wrap(t, chars) for _, t in items]
    heads = [wrap(h, int(bw / 7.6)) for h, _ in items]
    h = 46 + max(len(hd) * 17 + len(b) * 15.5 for hd, b in zip(heads, bodies)) + 14
    parts = []
    for i, ((hd, _), hl, bl) in enumerate(zip(items, heads, bodies)):
        x = i * (bw + gap)
        parts.append(f'<rect x="{x + 0.5:.1f}" y="0.5" width="{bw - 1:.1f}" height="{h - 1:.1f}" rx="6" fill="{TINT}" stroke="{BORDER}"/>')
        parts.append(f'<rect x="{x + 0.5:.1f}" y="0.5" width="{bw - 1:.1f}" height="5" rx="2" fill="{BLUE}"/>')
        parts.append(f'<circle cx="{x + 22:.1f}" cy="30" r="12" fill="{BLUE}"/>')
        parts.append(f'<text x="{x + 22:.1f}" y="34.5" text-anchor="middle" font-family="Open Sans, Arial, sans-serif" font-size="12.5" font-weight="700" fill="#ffffff">{i + 1}</text>')
        parts.append(svg_text(hl, x + 42, 35, 13, 600, "Jost"))
        parts.append(svg_text(bl, x + 14, 46 + len(hl) * 17 + 8, 11.5, 400, "Open Sans", TEXT))
        if i < n - 1:
            ax = x + bw + 6
            parts.append(f'<path d="M{ax:.1f} {h / 2:.1f} h{gap - 16} m-6 -6 l6 6 l-6 6" fill="none" stroke="{MUTED}" stroke-width="2"/>')
    summary = " Then ".join(f"{i + 1}: {hd}, {t}" for i, (hd, t) in enumerate(items))
    return figure(title, "".join(parts), h, summary)


def viz_cards(title, body):
    items = parse_items(body)
    n = len(items)
    cols = 3 if n in (3, 5, 6, 9) or n > 4 else 2 if n in (2, 4) else 1
    gap = 14
    cw = (W - gap * (cols - 1)) / cols
    chars = max(12, int(cw / 6.4))
    laid = [(wrap(h, int(cw / 7.6)), wrap(t, chars)) for h, t in items]
    rows = [laid[i:i + cols] for i in range(0, n, cols)]
    parts, y = [], 0
    summary = []
    for r, row in enumerate(rows):
        rh = 22 + max(len(hl) * 17 + len(bl) * 15 for hl, bl in row) + 12
        for c, (hl, bl) in enumerate(row):
            x = c * (cw + gap)
            parts.append(f'<rect x="{x + 0.5:.1f}" y="{y + 0.5:.1f}" width="{cw - 1:.1f}" height="{rh - 1:.1f}" rx="6" fill="#ffffff" stroke="{BORDER}"/>')
            parts.append(f'<rect x="{x + 0.5:.1f}" y="{y + 0.5:.1f}" width="5" height="{rh - 1:.1f}" rx="2" fill="{GOLD}"/>')
            parts.append(svg_text(hl, x + 16, y + 24, 13, 600, "Jost"))
            parts.append(svg_text(bl, x + 16, y + 24 + len(hl) * 17 + 4, 11.5))
        y += rh + gap
    for h, t in items:
        summary.append(f"{h}: {t}")
    return figure(title, "".join(parts), y - gap, " ".join(summary))


def viz_allow(title, body):
    yes = [l.strip()[1:].strip() for l in body.strip().splitlines() if l.strip().startswith("+")]
    no = [l.strip()[1:].strip() for l in body.strip().splitlines() if l.strip().startswith("-")]
    gap = 16
    cw = (W - gap) / 2
    chars = int((cw - 44) / 6.5)
    def column(x, label, items, color, mark):
        out = [f'<rect x="{x + 0.5:.1f}" y="0.5" width="{cw - 1:.1f}" height="HEIGHT" rx="6" fill="#ffffff" stroke="{BORDER}"/>',
               f'<rect x="{x + 0.5:.1f}" y="0.5" width="{cw - 1:.1f}" height="34" rx="6" fill="{color}"/>',
               f'<rect x="{x + 0.5:.1f}" y="20" width="{cw - 1:.1f}" height="15" fill="{color}"/>',
               f'<text x="{x + 16:.1f}" y="23" font-family="Jost, Arial, sans-serif" font-size="14" font-weight="600" fill="#ffffff">{esc(label)}</text>']
        y = 58
        for it in items:
            lines = wrap(it, chars)
            if mark == "yes":
                out.append(f'<path d="M{x + 16:.1f} {y - 4:.1f} l4 4 l8 -9" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>')
            else:
                out.append(f'<path d="M{x + 16:.1f} {y - 9:.1f} l9 9 m0 -9 l-9 9" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>')
            out.append(svg_text(lines, x + 36, y, 11.5))
            y += len(lines) * 15.5 + 10
        return out, y
    a, ya = column(0, "Allowed", yes, GREEN, "yes")
    b, yb = column(cw + gap, "Not allowed", no, RED, "no")
    h = max(ya, yb) + 4
    body_svg = "".join(a + b).replace("HEIGHT", f"{h - 1:.1f}")
    summary = "Allowed: " + "; ".join(yes) + ". Not allowed: " + "; ".join(no) + "."
    return figure(title, body_svg, h, summary)


VIZ = {"steps": viz_steps, "cards": viz_cards, "allow": viz_allow}


def inline(s):
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*|https://\S+)", s):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append(f"<strong>{esc(part[2:-2])}</strong>")
        elif part.startswith("https://"):
            url = part.rstrip(".,)")
            out.append(f'<a href="{html.escape(url)}">{esc(url)}</a>{esc(part[len(url):])}')
        else:
            out.append(esc(part))
    return "".join(out)


def body_html(md):
    lines = md.strip().splitlines()
    out, i = [], 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line or line.startswith("# "):
            i += 1
            continue
        m = re.match(r"^```(steps|cards|allow)\s*(.*)$", line)
        if m:
            kind, title = m.group(1), m.group(2).strip()
            block = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            out.append(VIZ[kind](title, "\n".join(block)))
            i += 1
            continue
        if line.startswith("## "):
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("### "):
            out.append(f"<h3>{inline(line[4:])}</h3>")
        elif line.startswith("> "):
            box = []
            while i < len(lines) and lines[i].startswith(">"):
                box.append(lines[i][1:].strip())
                i += 1
            out.append('<aside class="callout" role="note">' + body_html("\n".join(box)) + "</aside>")
            continue
        elif line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{inline(lines[i][2:])}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        elif re.match(r"^\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                text = re.sub(r"^\d+\. ", "", lines[i])
                items.append(f"<li>{inline(text)}</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head = "".join(f'<th scope="col">{inline(c)}</th>' for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
            continue
        else:
            out.append(f"<p>{inline(line)}</p>")
        i += 1
    return "\n".join(out)


CSS = """
@font-face { font-family: "Jost"; src: url("ASSETS/Jost-wght.ttf") format("truetype"); font-weight: 100 900; }
@font-face { font-family: "Open Sans"; src: url("ASSETS/OpenSans-VariableFont_wdth,wght.woff2") format("woff2-variations"); font-weight: 300 800; }
@page { size: Letter; margin: 0.7in 0.75in 0.75in 0.75in;
  @bottom-left { content: "FOOTER"; font: 7.5pt "Open Sans", Arial, sans-serif; color: #4b5563; }
  @bottom-right { content: "Page " counter(page) " of " counter(pages); font: 7.5pt "Open Sans", Arial, sans-serif; color: #4b5563; } }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Open Sans", Arial, Verdana, sans-serif; font-size: 10pt; line-height: 1.45; color: #1f1f1f; margin: 0; }
header.cover { margin-bottom: 12pt; }
.label { font-size: 8.5pt; font-weight: 600; color: #4b5563; margin: 0 0 4pt; }
.title-block { border-left: 0.375rem solid #e5b53b; padding-left: 12pt; }
h1 { font-family: "Jost", Arial, sans-serif; font-weight: 600; font-size: 21pt; line-height: 1.15; margin: 0 0 4pt; }
.lede { font-size: 11pt; margin: 0 0 5pt; }
.meta { font-size: 8pt; color: #4b5563; margin: 0; }
.status { display: inline-block; margin: 6pt 0 0; background: #e5b53b; color: #000; font-size: 7.5pt; font-weight: 600; padding: 2pt 7pt; border-radius: 3pt; }
h2 { font-family: "Jost", Arial, sans-serif; font-weight: 600; font-size: 13pt; margin: 13pt 0 4pt; padding-top: 6pt; border-top: 1px solid #d8dee4; break-after: avoid; }
h3 { font-family: "Jost", Arial, sans-serif; font-weight: 600; font-size: 11pt; margin: 8pt 0 3pt; break-after: avoid; }
p { margin: 0 0 6pt; }
h2 + p, h3 + p { break-after: avoid; }
ul, ol { margin: 0 0 6pt; padding-left: 16pt; }
li { margin: 0 0 2.5pt; break-inside: avoid; }
li::marker { color: #0777cf; }
a { color: #0777cf; word-break: break-all; }
.callout { border: 1px solid #d8dee4; border-left: 0.375rem solid #0777cf; background: #f5f9fd; padding: 7pt 11pt 2pt; margin: 2pt 0 8pt; break-inside: avoid; }
.callout h3 { margin-top: 0; }
figure.viz { margin: 6pt 0 10pt; break-inside: avoid; }
figure.viz figcaption { font-size: 8pt; color: #4b5563; margin-top: 3pt; }
table { width: 100%; border-collapse: collapse; margin: 2pt 0 8pt; font-size: 9pt; break-inside: avoid; }
th { text-align: left; background: #e6f2fb; }
th, td { border: 1px solid #d8dee4; padding: 3.5pt 6pt; vertical-align: top; }
section.sources li { font-size: 7.5pt; }
"""


def front_matter(text):
    meta = {}
    if text.startswith("---"):
        end = text.index("\n---", 3)
        for line in text[3:end].strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
        text = text[end + 4:]
    return meta, text


def find_chrome():
    for c in CHROME_CANDIDATES:
        if os.path.exists(c) or shutil.which(c):
            return c if os.path.exists(c) else shutil.which(c)
    raise SystemExit("Google Chrome or Chromium is required to print the PDF.")


def build(md_path, pdf_path, ui, html_out=None):
    meta, md = front_matter(open(md_path, encoding="utf-8").read())
    work = tempfile.mkdtemp()
    assets = os.path.join(work, "assets")
    os.makedirs(assets)
    for src in ["vendor/fonts/Jost-wght.ttf", "vendor/fonts/open-sans/OpenSans-VariableFont_wdth,wght.woff2"]:
        shutil.copy(os.path.join(ui, src), assets)
    title = meta.get("title", "Brief")
    footer = f"{title}  |  {meta.get('status', '').split('.')[0]}".replace('"', "")
    meta_line = " | ".join(x for x in [
        f"Prepared for {meta['prepared_for']}" if meta.get("prepared_for") else "",
        f"Prepared by {meta['prepared_by']}" if meta.get("prepared_by") else "",
        meta.get("date", ""), f"Version {meta['version']}" if meta.get("version") else ""] if x)
    content = re.sub(r"(<h2>Sources</h2>.*)$", r'<section class="sources">\1</section>', body_html(md), flags=re.S)
    css = CSS.replace("ASSETS", "assets").replace("FOOTER", footer)
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{esc(title)}</title>
<meta name="description" content="{html.escape(meta.get('short_description', ''))}"><style>{css}</style></head>
<body><main><header class="cover"><p class="label">{esc(meta.get('doc_type', 'Briefing note'))}</p><div class="title-block"><h1>{esc(title)}</h1>
<p class="lede">{esc(meta.get('short_description', ''))}</p><p class="meta">{esc(meta_line)}</p>
<p class="status">{esc(meta.get('status', ''))}</p></div></header>
{content}</main></body></html>"""
    page = os.path.join(work, "brief.html")
    open(page, "w", encoding="utf-8").write(doc)
    if html_out:
        shutil.copy(page, html_out)
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([find_chrome(), "--headless=new", "--disable-gpu", f"--user-data-dir={profile}",
                        "--no-pdf-header-footer", "--generate-pdf-document-outline",
                        f"--print-to-pdf={os.path.abspath(pdf_path)}", "file://" + page],
                       check=True, capture_output=True, timeout=120)
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("markdown")
    ap.add_argument("pdf")
    ap.add_argument("--ui", required=True, help="path to a marin-ui checkout")
    ap.add_argument("--html", help="also save the HTML used to print")
    a = ap.parse_args()
    build(a.markdown, a.pdf, a.ui, a.html)
