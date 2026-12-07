"""Build a briefing note as an editable Word document (the default deliverable).

The Word file is a working draft: readers add comments and questions in the
margin. Standard library only (no pip installs).

Follows marin-digital-standards: Arial for routine documents (brand/typography.md),
the County palette (brand/color.md), and accessibility/documents.md (real
headings, real lists, tables with header rows, title and language set in file
properties). No County logo or seal: a briefing note is not an official County
document.

Usage: python3 build_docx.py note.md "YY.MM.DD Topic - Briefing note (draft).docx"

Markdown supported
  Front matter: title, short_description, doc_type, prepared_for, prepared_by,
  date, status, version.
  '#' (skipped; the title comes from front matter), '##', '###', paragraphs,
  '-' lists, '1.' lists, pipe tables, '> ' callout box, **bold**, bare https links.
  Diagram fences become Word tables, so they stay editable and commentable:
    ```steps Title``` and ```cards Title``` with "Heading | text" lines,
    ```allow Title``` with "+ allowed" and "- not allowed" lines.
"""
import re
import sys
import zipfile
from datetime import datetime, timezone
from xml.sax.saxutils import escape

BLUE, GOLD, GREEN, RED = "0777CF", "E5B53B", "73784A", "B45340"
INK, MUTED, RULE, TINT, CARD = "1F1F1F", "595959", "D8DEE4", "F2F7FC", "F6F6F6"
TEXT_W = 10080  # Letter width minus 0.75 in margins, in twips
W_NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
BULLET, CELL_BULLET = 1, 2  # numIds; numbered lists start at 3


def parse_front_matter(text):
    meta = {}
    if text.startswith("---"):
        end = text.index("\n---", 3)
        for line in text[3:end].strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
        text = text[end + 4:]
    return meta, text


def borders(tag, spec):
    """spec: dict side -> (size, color), or None for no border."""
    out = []
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if side not in spec:
            continue
        v = spec[side]
        out.append(f'<w:{side} w:val="nil"/>' if v is None else
                   f'<w:{side} w:val="single" w:sz="{v[0]}" w:space="0" w:color="{v[1]}"/>')
    return f"<w:{tag}>{''.join(out)}</w:{tag}>"


NO_BORDERS = {s: None for s in ("top", "left", "bottom", "right", "insideH", "insideV")}
LINE = {"top": (4, RULE), "left": (4, RULE), "bottom": (4, RULE), "right": (4, RULE)}


class Doc:
    def __init__(self):
        self.body = []
        self.links = []
        self.figures = 0
        self.lists = 0

    def link_id(self, url):
        rid = f"rIdL{len(self.links) + 1}"
        self.links.append((rid, url))
        return rid

    @staticmethod
    def run(text, bold=False, color=None, size=None):
        rpr = ""
        if bold or color or size:
            rpr = "<w:rPr>" + ("<w:b/>" if bold else "") + (f'<w:color w:val="{color}"/>' if color else "")
            rpr += (f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>' if size else "") + "</w:rPr>"
        return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'

    def runs(self, text, bold=False, color=None):
        out = []
        for part in re.split(r"(\*\*[^*]+\*\*|https://\S+)", text):
            if not part:
                continue
            if part.startswith("**") and part.endswith("**"):
                out.append(self.run(part[2:-2], True, color))
            elif part.startswith("https://"):
                url = part.rstrip(".,)")
                tail = part[len(url):]
                rid = self.link_id(url)
                out.append(f'<w:hyperlink r:id="{rid}"><w:r><w:rPr><w:rStyle w:val="Hyperlink"/></w:rPr>'
                           f'<w:t xml:space="preserve">{escape(url)}</w:t></w:r></w:hyperlink>')
                if tail:
                    out.append(self.run(tail, bold, color))
            else:
                out.append(self.run(part, bold, color))
        return "".join(out)

    def p(self, text, style=None, num=None, bold=False, color=None):
        ppr = ""
        if style or num:
            ppr = "<w:pPr>" + (f'<w:pStyle w:val="{style}"/>' if style else "")
            ppr += (f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num}"/></w:numPr>' if num else "") + "</w:pPr>"
        return f"<w:p>{ppr}{self.runs(text, bold, color)}</w:p>"

    def add(self, xml):
        self.body.append(xml)

    @staticmethod
    def cell(content, width, fill=None, cell_borders=None, span=1):
        tcpr = f'<w:tcW w:w="{width}" w:type="dxa"/>'
        if span > 1:
            tcpr += f'<w:gridSpan w:val="{span}"/>'
        if cell_borders:
            tcpr += borders("tcBorders", cell_borders)
        if fill:
            tcpr += f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>'
        return f"<w:tc><w:tcPr>{tcpr}</w:tcPr>{content or '<w:p/>'}</w:tc>"

    @staticmethod
    def table(rows_xml, widths, spacing=0, header=True, margins=(80, 120, 80, 120), caption=""):
        grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
        tblpr = (f'<w:tblW w:w="{sum(widths)}" w:type="dxa"/>'
                 + (f'<w:tblCellSpacing w:w="{spacing}" w:type="dxa"/>' if spacing else "")
                 + borders("tblBorders", NO_BORDERS)
                 + '<w:tblLayout w:type="fixed"/>'
                 + f'<w:tblCellMar><w:top w:w="{margins[0]}" w:type="dxa"/><w:left w:w="{margins[1]}" w:type="dxa"/>'
                 + f'<w:bottom w:w="{margins[2]}" w:type="dxa"/><w:right w:w="{margins[3]}" w:type="dxa"/></w:tblCellMar>'
                 + f'<w:tblLook w:val="04A0" w:firstRow="{1 if header else 0}" w:lastRow="0" w:firstColumn="0" '
                 + 'w:lastColumn="0" w:noHBand="1" w:noVBand="1"/>'
                 + (f'<w:tblCaption w:val="{escape(caption)}"/>' if caption else ""))
        rows = []
        for i, r in enumerate(rows_xml):
            trpr = '<w:trPr><w:cantSplit/>' + ('<w:tblHeader/>' if header and i == 0 else "") + '</w:trPr>'
            rows.append(f"<w:tr>{trpr}{r}</w:tr>")
        return f"<w:tbl><w:tblPr>{tblpr}</w:tblPr><w:tblGrid>{grid}</w:tblGrid>{''.join(rows)}</w:tbl>"

    def spacer(self):
        self.add('<w:p><w:pPr><w:spacing w:before="0" w:after="60" w:line="240" w:lineRule="auto"/></w:pPr></w:p>')

    def caption(self, title):
        self.figures += 1
        cap = f"Figure {self.figures}. {title}"
        self.add(self.p(cap, "Caption"))
        return cap

    # Diagrams, as Word tables ------------------------------------------------
    def steps(self, title, items):
        cap = self.caption(title)
        widths = [TEXT_W // len(items)] * len(items)
        gap = {"right": (24, "FFFFFF")}
        head = "".join(self.cell(self.p(f"{k + 1}. {h}", "CellText", bold=True, color="FFFFFF"), w, BLUE, gap)
                       for k, ((h, _), w) in enumerate(zip(items, widths)))
        body = "".join(self.cell(self.p(t, "CellText"), w, TINT, gap) for (_, t), w in zip(items, widths))
        self.add(self.table([head, body], widths, caption=cap))
        self.spacer()

    def cards(self, title, items):
        cap = self.caption(title)
        cols = 2 if len(items) > 1 else 1
        widths = [TEXT_W // cols] * cols
        card_b = {"left": (24, GOLD), "top": None, "bottom": None, "right": None}
        rows = []
        for k in range(0, len(items), cols):
            chunk = items[k:k + cols]
            span = cols if len(chunk) == 1 else 1
            rows.append("".join(
                self.cell(self.p(h, "CellText", bold=True) + (self.p(t, "CellText") if t else ""),
                          widths[0] * span, CARD, card_b, span) for h, t in chunk))
        self.add(self.table(rows, widths, spacing=60, header=False, caption=cap))
        self.spacer()

    def allow(self, title, yes, no):
        cap = self.caption(title)
        widths = [TEXT_W // 2] * 2
        head = (self.cell(self.p("Allowed", "CellText", bold=True, color="FFFFFF"), widths[0], GREEN, LINE)
                + self.cell(self.p("Not allowed", "CellText", bold=True, color="FFFFFF"), widths[1], RED, LINE))
        lists = ["".join(self.p(x, "CellText", num=CELL_BULLET) for x in group) for group in (yes, no)]
        body = "".join(self.cell(c, w, None, LINE) for c, w in zip(lists, widths))
        self.add(self.table([head, body], widths, caption=cap))
        self.spacer()

    # Other blocks -------------------------------------------------------------
    def data_table(self, rows):
        ncols = len(rows[0])
        widths = [2800, TEXT_W - 2800] if ncols == 2 else [TEXT_W // ncols] * ncols
        out = ["".join(self.cell(self.p(c, "CellText", bold=(i == 0)), w, "E6F2FB" if i == 0 else None, LINE)
                       for c, w in zip(r, widths)) for i, r in enumerate(rows)]
        self.add(self.table(out, widths))
        self.spacer()

    def callout(self, lines):
        parts = []
        for ln in lines:
            if ln.startswith("### "):
                parts.append(self.p(ln[4:], "CellText", bold=True))
            elif ln.startswith("- "):
                parts.append(self.p(ln[2:], "CellText", num=CELL_BULLET))
            elif ln:
                parts.append(self.p(ln, "CellText"))
        b = {"left": (36, BLUE), "top": (4, RULE), "bottom": (4, RULE), "right": (4, RULE)}
        self.add(self.table([self.cell("".join(parts), TEXT_W, TINT, b)], [TEXT_W], header=False,
                            margins=(120, 200, 80, 200)))
        self.spacer()


def pstyle(sid, name, ppr="", rpr=""):
    return (f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{name}"/><w:basedOn w:val="Normal"/>'
            f'<w:next w:val="Normal"/><w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


def size(half_points):
    return f'<w:sz w:val="{half_points}"/><w:szCs w:val="{half_points}"/>'


STYLES = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles {W_NS}>'
          '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial" w:eastAsia="Arial"/>'
          f'<w:color w:val="{INK}"/>{size(21)}<w:lang w:val="en-US"/></w:rPr></w:rPrDefault>'
          '<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
          '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>'
          + pstyle("Label", "Label", '<w:spacing w:after="60"/>', f'<w:b/><w:color w:val="{MUTED}"/>{size(18)}')
          + pstyle("Title", "Title",
                   f'<w:keepNext/><w:pBdr><w:left w:val="single" w:sz="36" w:space="10" w:color="{GOLD}"/></w:pBdr>'
                   '<w:spacing w:after="80" w:line="240" w:lineRule="auto"/><w:ind w:left="240"/>',
                   f'<w:b/><w:color w:val="000000"/>{size(40)}')
          + pstyle("Subtitle", "Subtitle", '<w:spacing w:after="80"/>', size(24))
          + pstyle("Meta", "Meta", '<w:spacing w:after="80"/>', f'<w:color w:val="{MUTED}"/>{size(17)}')
          + pstyle("Status", "Status", f'<w:shd w:val="clear" w:color="auto" w:fill="{GOLD}"/><w:spacing w:before="40" w:after="240"/>',
                   f'<w:b/><w:color w:val="000000"/>{size(17)}')
          + pstyle("Heading1", "heading 1",
                   f'<w:keepNext/><w:keepLines/><w:pBdr><w:top w:val="single" w:sz="4" w:space="6" w:color="{RULE}"/></w:pBdr>'
                   '<w:spacing w:before="280" w:after="100"/><w:outlineLvl w:val="0"/>',
                   f'<w:b/><w:color w:val="{BLUE}"/>{size(28)}')
          + pstyle("Heading2", "heading 2", '<w:keepNext/><w:spacing w:before="200" w:after="80"/><w:outlineLvl w:val="1"/>',
                   f'<w:b/>{size(23)}')
          + pstyle("Caption", "caption", '<w:keepNext/><w:spacing w:before="120" w:after="80"/>',
                   f'<w:b/><w:color w:val="{MUTED}"/>{size(18)}')
          + pstyle("CellText", "Cell text", '<w:spacing w:before="20" w:after="40" w:line="252" w:lineRule="auto"/>', size(19))
          + pstyle("ListParagraph", "List Paragraph", '<w:spacing w:after="60"/><w:ind w:left="720"/>')
          + pstyle("Source", "Source", '<w:spacing w:after="60"/>', size(17))
          + pstyle("Footer", "footer", '<w:tabs><w:tab w:val="right" w:pos="10080"/></w:tabs><w:spacing w:after="0"/>',
                   f'<w:color w:val="{MUTED}"/>{size(16)}')
          + f'<w:style w:type="character" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/><w:rPr><w:color w:val="{BLUE}"/>'
          '<w:u w:val="single"/></w:rPr></w:style></w:styles>')


def build(md_path, out_path):
    meta, text = parse_front_matter(open(md_path, encoding="utf-8").read())
    doc = Doc()
    title = meta.get("title", "Briefing note")

    # Header block: label, title, description, who and when, status. No logo or seal.
    doc.add(doc.p(meta.get("doc_type", "Briefing note"), "Label"))
    doc.add(doc.p(title, "Title"))
    if meta.get("short_description"):
        doc.add(doc.p(meta["short_description"], "Subtitle"))
    meta_line = " | ".join(x for x in [
        f"Prepared for {meta['prepared_for']}" if meta.get("prepared_for") else "",
        f"Prepared by {meta['prepared_by']}" if meta.get("prepared_by") else "",
        meta.get("date", ""), f"Version {meta['version']}" if meta.get("version") else ""] if x)
    if meta_line:
        doc.add(doc.p(meta_line, "Meta"))
    if meta.get("status"):
        doc.add(doc.p(meta["status"], "Status"))

    lines = text.strip().splitlines()
    i, in_numbered, in_sources = 0, False, False
    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            in_numbered = False
            i += 1
            continue
        if line.startswith(">"):
            block = []
            while i < len(lines) and lines[i].startswith(">"):
                block.append(lines[i].lstrip(">").strip())
                i += 1
            doc.callout(block)
            continue
        fence = re.match(r"^```(steps|cards|allow)\s*(.*)$", line)
        if fence:
            kind, ftitle = fence.group(1), fence.group(2).strip()
            items = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                if lines[i].strip():
                    items.append(lines[i].strip())
                i += 1
            i += 1
            if kind == "allow":
                doc.allow(ftitle, [x[1:].strip() for x in items if x.startswith("+")],
                          [x[1:].strip() for x in items if x.startswith("-")])
            else:
                pairs = [(a.strip(), b.strip()) for a, _, b in (x.partition("|") for x in items)]
                (doc.steps if kind == "steps" else doc.cards)(ftitle, pairs)
            continue
        if line.startswith("# "):
            pass  # the title comes from front matter
        elif line.startswith("## "):
            in_sources = line[3:].strip().lower() == "sources"
            doc.add(doc.p(line[3:], "Heading1"))
        elif line.startswith("### "):
            doc.add(doc.p(line[4:], "Heading2"))
        elif line.startswith("- "):
            doc.add(doc.p(line[2:], "ListParagraph", num=BULLET))
        elif re.match(r"^\d+\. ", line):
            if not in_numbered:
                doc.lists += 1
                in_numbered = True
            doc.add(doc.p(re.sub(r"^\d+\. ", "", line), "Source" if in_sources else "ListParagraph",
                          num=CELL_BULLET + doc.lists))
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            doc.data_table(rows)
            continue
        else:
            doc.add(doc.p(line, "Source" if in_sources else None))
        i += 1

    status_short = meta.get("status", "").split(".")[0]
    footer_text = f"{title}  |  {status_short}" if status_short else title
    sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/>'
            '<w:pgSz w:w="12240" w:h="15840"/>'
            '<w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080" w:header="600" w:footer="500" w:gutter="0"/>'
            '</w:sectPr>')
    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {W_NS}><w:body>'
                + "".join(doc.body) + sect + "</w:body></w:document>")

    def field(code):
        return (f'<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> {code} </w:instrText></w:r>'
                '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>')
    footer = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {W_NS}>'
              f'<w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr>{Doc.run(footer_text)}<w:r><w:tab/></w:r>'
              f'{Doc.run("Page ")}{field("PAGE")}{Doc.run(" of ")}{field("NUMPAGES")}</w:p></w:ftr>')

    def abstract(aid, fmt, text, left, hang):
        return (f'<w:abstractNum w:abstractNumId="{aid}"><w:multiLevelType w:val="singleLevel"/>'
                f'<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:lvlText w:val="{text}"/>'
                f'<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="{left}" w:hanging="{hang}"/></w:pPr>'
                f'<w:rPr><w:color w:val="{BLUE}"/></w:rPr></w:lvl></w:abstractNum>')
    nums = [abstract(0, "bullet", "•", 540, 270), abstract(1, "bullet", "•", 300, 220)]
    insts = ['<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>',
             '<w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>']
    for n in range(1, doc.lists + 1):
        nums.append(abstract(n + 1, "decimal", "%1.", 540, 360))
        insts.append(f'<w:num w:numId="{n + 2}"><w:abstractNumId w:val="{n + 1}"/></w:num>')
    numbering = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering {W_NS}>'
                 + "".join(nums) + "".join(insts) + "</w:numbering>")

    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
    rels = [f'<Relationship Id="rIdStyles" Type="{rel}styles" Target="styles.xml"/>',
            f'<Relationship Id="rIdNum" Type="{rel}numbering" Target="numbering.xml"/>',
            f'<Relationship Id="rIdSettings" Type="{rel}settings" Target="settings.xml"/>',
            f'<Relationship Id="rIdFooter" Type="{rel}footer" Target="footer1.xml"/>']
    for rid, url in doc.links:
        rels.append(f'<Relationship Id="{rid}" Type="{rel}hyperlink" Target="{escape(url)}" TargetMode="External"/>')

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ct = "application/vnd.openxmlformats-officedocument."
    parts = {
        "[Content_Types].xml": f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="{ct}wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="{ct}wordprocessingml.styles+xml"/>
<Override PartName="/word/numbering.xml" ContentType="{ct}wordprocessingml.numbering+xml"/>
<Override PartName="/word/settings.xml" ContentType="{ct}wordprocessingml.settings+xml"/>
<Override PartName="/word/footer1.xml" ContentType="{ct}wordprocessingml.footer+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
<Override PartName="/docProps/app.xml" ContentType="{ct}extended-properties+xml"/>
</Types>''',
        "_rels/.rels": f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="{rel}officeDocument" Target="word/document.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
<Relationship Id="rId3" Type="{rel}extended-properties" Target="docProps/app.xml"/>
</Relationships>''',
        "word/_rels/document.xml.rels": ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                                         '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                                         + "".join(rels) + "</Relationships>"),
        "word/document.xml": document,
        "word/styles.xml": STYLES,
        "word/numbering.xml": numbering,
        "word/footer1.xml": footer,
        "word/settings.xml": (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings {W_NS}>'
                              '<w:defaultTabStop w:val="720"/><w:themeFontLang w:val="en-US"/></w:settings>'),
        "docProps/core.xml": f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<dc:title>{escape(title)}</dc:title><dc:subject>{escape(meta.get("short_description", ""))}</dc:subject><dc:creator>{escape(meta.get("prepared_by", ""))}</dc:creator>
<cp:keywords>{escape(meta.get("doc_type", "Briefing note"))}; working draft</cp:keywords><dc:language>en-US</dc:language>
<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>
</cp:coreProperties>''',
        "docProps/app.xml": '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office Word</Application></Properties>''',
    }
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(sys.argv[1], sys.argv[2])
