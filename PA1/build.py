import json
import pathlib
import re
import subprocess
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape

from PIL import Image

PAGE_W, PAGE_H = 11906, 16838
MARGIN_L, MARGIN_R, MARGIN_T, MARGIN_B = 1701, 851, 1134, 1134
TEXT_W = PAGE_W - MARGIN_L - MARGIN_R
EMU = 635

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')

def front_matter(md):
    lines = md.split("\n")
    if lines[0].strip() != "---":
        raise SystemExit("front matter with the title page is missing")
    end = lines.index("---", 1)
    title, toc = [], True
    for line in lines[1:end]:
        style, _, text = line.partition(":")
        style, text = style.strip(), text.strip()
        if style == "TOC":
            toc = text.lower() != "no"
        elif style:
            title.append((text, style))
    return title, toc

INLINE = re.compile(r"(<https?://[^>\s]+>|\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|\*[^*\s][^*]*?\*)")


URL = re.compile(r"(https?://[^\s<>]+[^\s<>.,;:)])")
LINKS = {}


def link(url, props):
    rid = LINKS.setdefault(url, f"rIdL{len(LINKS) + 1}")
    return (f'<w:hyperlink r:id="{rid}" w:history="1"><w:r><w:rPr>{props}<w:color w:val="1F4E9A"/><w:u w:val="single"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(url)}</w:t></w:r></w:hyperlink>')


def runs(text, size=None, bold=False, italic=False):
    out = []
    for part in INLINE.split(text):
        if not part:
            continue
        b, i, mono = bold, italic, False
        if part.startswith("<http") and part.endswith(">"):
            part = part[1:-1]
        elif part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("`") and part.endswith("`"):
            part, mono = part[1:-1], True
        elif part.startswith("[") and "](" in part:
            part = part[1:part.index("](")]
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        props = ""
        if mono:
            props += '<w:rFonts w:ascii="Liberation Mono" w:hAnsi="Liberation Mono" w:cs="Liberation Mono"/>'
        if b:
            props += "<w:b/>"
        if i:
            props += "<w:i/>"
        sz = size if not mono else (size or 24) - 3
        if sz:
            props += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
        rpr = f"<w:rPr>{props}</w:rPr>" if props else ""
        for piece in ([part] if mono else URL.split(part)):
            if not piece:
                continue
            if not mono and URL.fullmatch(piece):
                out.append(link(piece, props))
            else:
                out.append(f'<w:r>{rpr}<w:t xml:space="preserve">{escape(piece)}</w:t></w:r>')
    return "".join(out)


def para(text, style=None, extra="", size=None, bold=False, italic=False):
    if style in (None, "Reference") and URL.search(text):
        extra += '<w:jc w:val="left"/>'
    ppr = (f'<w:pStyle w:val="{style}"/>' if style else "") + extra
    return f'<w:p>{"<w:pPr>" + ppr + "</w:pPr>" if ppr else ""}{runs(text, size, bold, italic)}</w:p>'


def page_break():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def plain(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.replace("**", "").replace("`", "")


def widths_for(rows, size):
    n = len(rows[0])
    cell = lambda r, j: plain(r[j]) if j < len(r) else ""
    longest = [max(len(cell(r, j)) for r in rows) for j in range(n)]
    word = [max((len(w) for r in rows for w in cell(r, j).split()), default=2) for j in range(n)]
    char = 6 * size
    floor = [int((w + 1) * char + 180) for w in word]
    weight = [max(l, 4) ** 0.7 for l in longest]
    widths = [int(TEXT_W * w / sum(weight)) for w in weight]
    for _ in range(n):
        short = [j for j in range(n) if widths[j] < floor[j]]
        if not short:
            break
        for j in short:
            widths[j] = floor[j]
        rest = [j for j in range(n) if j not in short and widths[j] > floor[j]]
        excess = sum(widths) - TEXT_W
        if excess <= 0 or not rest:
            break
        total = sum(widths[j] - floor[j] for j in rest)
        for j in rest:
            widths[j] -= int(excess * (widths[j] - floor[j]) / total)
    scale = TEXT_W / sum(widths)
    return [int(w * scale) for w in widths]


def table(rows):
    n = len(rows[0])
    size = 18 if n >= 6 else 20
    widths = widths_for(rows, size)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    body = []
    for r, row in enumerate(rows):
        row = row + [""] * (n - len(row))
        trpr = "<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>" if r == 0 else "<w:trPr><w:cantSplit/></w:trPr>"
        cells = []
        for j, text in enumerate(row):
            shade = '<w:shd w:val="clear" w:color="auto" w:fill="E7E9EC"/>' if r == 0 else ""
            cells.append(f'<w:tc><w:tcPr><w:tcW w:type="dxa" w:w="{widths[j]}"/>{shade}</w:tcPr>'
                         f'{para(text, "TableText", size=size, bold=(r == 0))}</w:tc>')
        body.append(f"<w:tr>{trpr}{''.join(cells)}</w:tr>")
    return (f'<w:tbl><w:tblPr><w:tblStyle w:val="Grid"/><w:tblW w:type="dxa" w:w="{TEXT_W}"/>'
            f'<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar></w:tblPr>'
            f"<w:tblGrid>{grid}</w:tblGrid>{''.join(body)}</w:tbl>" + para("", "AfterTable"))


def code(lines):
    return "".join(para_code(l) for l in lines)


def para_code(line):
    return (f'<w:p><w:pPr><w:pStyle w:val="Code"/></w:pPr><w:r><w:rPr></w:rPr>'
            f'<w:t xml:space="preserve">{escape(line)}</w:t></w:r></w:p>')


class Doc:
    def __init__(self, src):
        self.src = src
        self.images = []
        self.tables = 0
        self.figures = 0
        self.headings = []

    def image(self, path, caption):
        path = pathlib.Path(path)
        with Image.open(path) as im:
            w, h = im.size
        cx = TEXT_W * EMU
        cy = int(cx * h / w)
        limit = 9000 * EMU
        if cy > limit:
            cx, cy = int(cx * limit / cy), limit
        self.images.append(path)
        n = len(self.images)
        rid = f"rIdImg{n}"
        self.figures += 1
        drawing = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
                   f'<wp:docPr id="{n}" name="Figure {n}"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                   f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{n}" name="image{n}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
                   f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
                   f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
                   f"</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>")
        return (f'<w:p><w:pPr><w:pStyle w:val="FigureBox"/></w:pPr>{drawing}</w:p>'
                + para(f"Figure {self.figures}. {caption}", "FigureCaption"))

    def body(self, md, toc):
        lines = md.split("\n")
        lines = lines[lines.index(next(l for l in lines if l.startswith("## 1."))):]
        out = []
        h2 = h3 = 0
        i = 0
        refs = False
        para_buf = []

        def flush():
            if para_buf:
                text = " ".join(x.strip() for x in para_buf)
                if not getattr(self, "first", None):
                    self.first = " ".join(plain(text).split()[:6])
                out.append(para(text, "Reference" if refs else None))
                para_buf.clear()

        while i < len(lines):
            line = lines[i]
            if not line.strip():
                flush(); i += 1; continue
            if line.startswith("```"):
                flush()
                j = i + 1
                block = []
                while not lines[j].startswith("```"):
                    block.append(lines[j]); j += 1
                out.append(code(block) + para("", "AfterTable"))
                i = j + 1; continue
            if line.startswith("## "):
                flush()
                title = line[3:].strip()
                m = re.match(r"(\d+)\.\s+(.*)", title)
                if m:
                    h2, h3 = int(m.group(1)), 0
                    title = f"{h2} {m.group(2)}"
                refs = title == "References"
                self.headings.append((1, title))
                out.append(para(title, "Heading1"))
                i += 1; continue
            if line.startswith("### "):
                flush()
                title = line[4:].strip()
                if re.match(r"\d+\.\d+\s", title):
                    h3 = int(title.split()[0].split(".")[1])
                else:
                    h3 += 1
                    title = f"{h2}.{h3} {title}"
                self.headings.append((2, title))
                out.append(para(title, "Heading2"))
                i += 1; continue
            if line.startswith("Table: "):
                flush()
                self.tables += 1
                out.append(para(f"Table {self.tables}. {line[7:].strip()}", "TableCaption"))
                i += 1; continue
            if line.startswith("|"):
                flush()
                rows = []
                while i < len(lines) and lines[i].startswith("|"):
                    if not re.match(r"^\|[-|\s:]+\|$", lines[i]):
                        rows.append([c.strip() for c in lines[i].strip().strip("|").split(" | ")])
                    i += 1
                out.append(table(rows))
                continue
            m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line.strip())
            if m:
                flush()
                out.append(self.image(self.resolve(m.group(2)), m.group(1)))
                i += 1; continue
            m = re.match(r"^(\s*)(-|\d+\.)\s+(.*)", line)
            if m:
                flush()
                marker = "•" if m.group(2) == "-" else m.group(2)
                text = m.group(3)
                j = i + 1
                while j < len(lines) and lines[j].strip() and not re.match(r"^(\s*)(-|\d+\.)\s+", lines[j]) and lines[j].startswith("  "):
                    text += " " + lines[j].strip(); j += 1
                jc = '<w:jc w:val="left"/>' if URL.search(text) else ""
                out.append(f'<w:p><w:pPr><w:pStyle w:val="ListPara"/>{jc}</w:pPr>{runs(marker)}<w:r><w:tab/></w:r>{runs(text)}</w:p>')
                i = j; continue
            para_buf.append(line)
            i += 1
        flush()
        return "".join(out)

    def resolve(self, rel):
        path = (self.src.parent / rel)
        if path.suffix == ".svg":
            dot = path.with_suffix(".dot")
            png = pathlib.Path(self.tmp) / (dot.stem + ".png")
            subprocess.run(["dot", "-Tpng", "-Gdpi=220", str(dot), "-o", str(png)], check=True)
            return png
        return path

    def toc(self, pages):
        out = [para("Contents", "TocTitle")]
        for level, title in self.headings_for_toc:
            page = pages.get(title, "")
            tab = f'<w:r><w:tab/></w:r><w:r><w:t>{page}</w:t></w:r>'
            out.append(f'<w:p><w:pPr><w:pStyle w:val="TOC{level}"/></w:pPr>{runs(title)}{tab}</w:p>')
        return "".join(out)


STYLES = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {NS}>
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/><w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="en-GB"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="288" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:pPr><w:ind w:firstLine="0"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="360" w:after="160"/><w:jc w:val="left"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="240" w:after="100"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TableText"><w:name w:val="Table Text"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TableCaption"><w:name w:val="Table Caption"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="60"/><w:jc w:val="left"/></w:pPr><w:rPr><w:i/><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="FigureBox"><w:name w:val="Figure"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="FigureCaption"><w:name w:val="Figure Caption"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="200"/><w:jc w:val="center"/></w:pPr><w:rPr><w:i/><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="AfterTable"><w:name w:val="After Table"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="80" w:line="240" w:lineRule="auto"/></w:pPr><w:rPr><w:sz w:val="12"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Code"><w:name w:val="Code"/><w:basedOn w:val="Normal"/><w:pPr><w:keepLines/><w:keepNext/><w:shd w:val="clear" w:color="auto" w:fill="F3F4F6"/><w:spacing w:after="0" w:line="220" w:lineRule="auto"/><w:ind w:left="113" w:right="113"/><w:jc w:val="left"/></w:pPr><w:rPr><w:rFonts w:ascii="Liberation Mono" w:hAnsi="Liberation Mono" w:cs="Liberation Mono"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListPara"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:pPr><w:tabs><w:tab w:val="left" w:pos="567"/></w:tabs><w:spacing w:after="60"/><w:ind w:left="567" w:hanging="283"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Reference"><w:name w:val="Reference"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="100" w:line="252" w:lineRule="auto"/><w:ind w:left="567" w:hanging="567"/><w:jc w:val="left"/></w:pPr><w:rPr><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="240" w:after="240" w:line="300" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr><w:rPr><w:b/><w:sz w:val="32"/><w:szCs w:val="32"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="240"/><w:jc w:val="center"/></w:pPr><w:rPr><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TitleSmall"><w:name w:val="Title Small"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="60"/><w:jc w:val="center"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TitleRight"><w:name w:val="Title Right"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="80"/><w:ind w:left="3969"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Spacer"><w:name w:val="Spacer"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="1600" w:after="0"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TocTitle"><w:name w:val="TOC Title"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="240"/><w:jc w:val="center"/></w:pPr><w:rPr><w:b/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC1"><w:name w:val="toc 1"/><w:basedOn w:val="Normal"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{TEXT_W}"/></w:tabs><w:spacing w:before="80" w:after="40"/><w:jc w:val="left"/></w:pPr><w:rPr><w:b/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC2"><w:name w:val="toc 2"/><w:basedOn w:val="Normal"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{TEXT_W}"/></w:tabs><w:spacing w:after="20"/><w:ind w:left="340"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="table" w:styleId="Grid"><w:name w:val="Grid"/><w:tblPr><w:tblBorders>
<w:top w:val="single" w:sz="4" w:space="0" w:color="7F7F7F"/><w:left w:val="single" w:sz="4" w:space="0" w:color="7F7F7F"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="7F7F7F"/><w:right w:val="single" w:sz="4" w:space="0" w:color="7F7F7F"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="7F7F7F"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="7F7F7F"/>
</w:tblBorders></w:tblPr></w:style>
</w:styles>"""

FOOTER = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr {NS}><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:t>1</w:t></w:r><w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>"""
EMPTY_FOOTER = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:ftr {NS}><w:p/></w:ftr>'


def write_docx(doc, body, out):
    links_rels = "".join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target="{escape(url, {chr(34): "&quot;"})}" TargetMode="External"/>'
                         for url, rid in LINKS.items())
    images_rels = "".join(f'<Relationship Id="rIdImg{k}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image{k}.png"/>'
                          for k in range(1, len(doc.images) + 1))
    sect = (f'<w:sectPr><w:footerReference w:type="default" r:id="rIdF1"/><w:footerReference w:type="first" r:id="rIdF2"/>'
            f'<w:pgSz w:w="{PAGE_W}" w:h="{PAGE_H}"/><w:pgMar w:top="{MARGIN_T}" w:right="{MARGIN_R}" w:bottom="{MARGIN_B}" w:left="{MARGIN_L}" w:header="567" w:footer="567" w:gutter="0"/><w:titlePg/></w:sectPr>')
    document = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:document {NS}><w:body>{body}{sect}</w:body></w:document>'
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
                   '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                   '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
                   '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
                   '<Override PartName="/word/footer2.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr("word/_rels/document.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rIdS" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                   '<Relationship Id="rIdF1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>'
                   f'<Relationship Id="rIdF2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer2.xml"/>{images_rels}{links_rels}</Relationships>')
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("word/footer1.xml", FOOTER)
        z.writestr("word/footer2.xml", EMPTY_FOOTER)
        for k, p in enumerate(doc.images, 1):
            z.write(p, f"word/media/image{k}.png")


def to_pdf(docx, pdf, tmp):
    subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/lo", "--headless", "--convert-to", "pdf", "--outdir", tmp, str(docx)],
                   check=True, capture_output=True, timeout=240)
    pathlib.Path(pdf).write_bytes((pathlib.Path(tmp) / (pathlib.Path(docx).stem + ".pdf")).read_bytes())


def heading_pages(pdf, headings, first):
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
    texts = [" ".join(subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), pdf, "-"], capture_output=True, text=True).stdout.split()) for p in range(1, n + 1)]
    start = next(p for p in range(1, n + 1) if first in texts[p - 1])
    pages = {}
    for level, title in headings:
        key = " ".join(title.split())
        for p in range(start, n + 1):
            if key in texts[p - 1]:
                pages[title] = p
                start = p
                break
    return pages


def build(src, out_docx, out_pdf):
    src = pathlib.Path(src).resolve()
    md = src.read_text(encoding="utf-8")
    title_page, with_toc = front_matter(md)
    with tempfile.TemporaryDirectory() as tmp:
        pages = {}
        for _ in range(2 if with_toc else 1):
            doc = Doc(src)
            doc.tmp = tmp
            body = doc.body(md, None)
            doc.headings_for_toc = doc.headings
            title = "".join(para(t, s) for t, s in title_page)
            toc = doc.toc(pages) + page_break() if with_toc else ""
            full = title + page_break() + toc + body
            write_docx(doc, full, out_docx)
            to_pdf(out_docx, out_pdf, tmp)
            if with_toc:
                pages = heading_pages(out_pdf, doc.headings, doc.first)
    print(json.dumps({"tables": doc.tables, "figures": doc.figures, "headings": len(doc.headings)}))


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[3])
