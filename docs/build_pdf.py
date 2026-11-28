"""Build the printable PDFs from their Markdown sources.

Requires ReportLab and the DejaVu fonts. Run from any directory:

    python docs/build_pdf.py                 # report.md and review-card.md
    python docs/build_pdf.py --fonts DIR     # if the fonts are not found

The Markdown subset is the one these two documents use: headings, paragraphs,
bold, italics, links, pipe tables, ordered and bulleted items, and simple TeX
(subscripts, superscripts, a few symbols). Unsupported TeX stops the build.
"""
import argparse
import html
import importlib.util
import io
import os
import posixpath
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle

HERE = Path(__file__).resolve().parent
REPOSITORY = "https://github.com/ycmath/gpt_misalign/blob/main/"
DOCUMENTS = {"report.md": "TECHNICAL REPORT", "review-card.md": "REVIEW CARD"}
FACES = {"Serif": "DejaVuSerif.ttf", "Serif-Bold": "DejaVuSerif-Bold.ttf",
         "Serif-Italic": "DejaVuSerif-Italic.ttf", "Serif-BoldItalic": "DejaVuSerif-BoldItalic.ttf",
         "Sans": "DejaVuSans.ttf", "Sans-Bold": "DejaVuSans-Bold.ttf", "Mono": "DejaVuSansMono.ttf"}
INK, ACCENT = colors.HexColor("#182F39"), colors.HexColor("#135952")
RULE, LINE = colors.HexColor("#AFC8C3"), colors.HexColor("#9DB7B1")
HEAD_FILL, ZEBRA = colors.HexColor("#E5EFED"), colors.HexColor("#F4F7F6")
MARGIN = 51
SYMBOLS = {
    "tau": "τ", "beta": "β", "alpha": "α", "kappa": "κ",
    "epsilon": "ε", "varepsilon": "ε", "ell": '<font face="Sans">ℓ</font>', "nu": "ν", "eta": "η",
    "pi": "π", "theta": "θ", "lambda": "λ", "mu": "μ", "sigma": "σ",
    "rho": "ρ", "gamma": "γ", "delta": "δ",
    "Delta": "Δ", "Gamma": "Γ", "Omega": "Ω", "Sigma": "Σ",
    "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "neq": "≠", "ne": "≠",
    "approx": "≈", "sim": "∼", "simeq": "≃", "equiv": "≡", "propto": "∝",
    "in": "∈", "notin": "∉", "subset": "⊂", "subseteq": "⊆",
    "cup": "∪", "cap": "∩", "times": "×", "cdot": "·", "pm": "±", "mp": "∓",
    "mid": "|", "parallel": "∥", "|": "‖",
    "forall": "∀", "exists": "∃", "infty": "∞", "emptyset": '<font face="Sans">∅</font>',
    "to": "→", "rightarrow": "→", "leftarrow": "←", "leftrightarrow": "↔",
    "Rightarrow": "⇒", "Leftarrow": "⇐", "Leftrightarrow": "⇔", "mapsto": "↦",
    "ldots": "…", "dots": "…", "cdots": "···",
    "bar": "\u0304", "quad": " ", "qquad": "  ",
    ",": " ", ";": " ", ":": " ", "!": "", " ": " ",
    "%": "%", "_": "_", "{": "{", "}": "}", "&": "&", "#": "#",
}


def register_fonts(directory):
    candidates = [directory, os.environ.get("DEJAVU_DIR"), "/usr/share/fonts/truetype/dejavu",
                  "/usr/share/fonts/dejavu", "/Library/Fonts", Path.home() / "Library" / "Fonts"]
    bundled = importlib.util.find_spec("matplotlib")
    if bundled and bundled.origin:
        candidates.append(Path(bundled.origin).parent / "mpl-data" / "fonts" / "ttf")
    for candidate in candidates:
        if candidate and all((Path(candidate) / name).is_file() for name in FACES.values()):
            for face, name in FACES.items():
                pdfmetrics.registerFont(TTFont(face, str(Path(candidate) / name)))
            pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold",
                                          italic="Serif-Italic", boldItalic="Serif-BoldItalic")
            pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold",
                                          italic="Sans", boldItalic="Sans-Bold")
            return
    sys.exit("DejaVu fonts not found. Pass --fonts DIR or set DEJAVU_DIR.")


def tex(source):
    """Translate the small TeX subset into ReportLab paragraph markup."""
    out, i = [], 0

    def group(j):
        while j < len(source) and source[j].isspace():
            j += 1
        if source[j] == "{":
            depth, k = 1, j + 1
            while depth:
                depth += {"{": 1, "}": -1}.get(source[k], 0)
                k += 1
            return source[j + 1:k - 1], k
        if source[j] == "\\":
            match = re.match(r"\\([A-Za-z]+|.)", source[j:])
            return match.group(0), j + match.end()
        return source[j], j + 1

    while i < len(source):
        ch = source[i]
        if ch == "\\":
            match = re.match(r"\\([A-Za-z]+|.)", source[i:])
            name, i = match.group(1), i + match.end()
            if name in ("mathrm", "text", "operatorname"):
                body, i = group(i)
                out.append(html.escape(body))
            elif name in ("mathbf", "textbf"):
                body, i = group(i)
                out.append(f"<b>{tex(body)}</b>")
            elif name in ("mathit", "textit", "emph", "mathcal"):
                body, i = group(i)
                out.append(f"<i>{tex(body)}</i>")
            elif name in ("mathtt", "texttt"):
                body, i = group(i)
                out.append(f'<font face="Mono" size="9.5">{html.escape(body)}</font>')
            elif name in ("bar", "overline", "hat", "tilde"):
                mark = {"bar": "\u0304", "overline": "\u0304", "hat": "\u0302", "tilde": "\u0303"}[name]
                body, i = group(i)
                rendered = tex(body)
                if re.search(r"</(?:i|b)>$", rendered):
                    rendered = re.sub(r"(</(?:i|b)>)$", mark + r"\1", rendered)
                else:
                    rendered = rendered + mark
                out.append(rendered)
            elif name == "frac":
                num, i = group(i)
                den, i = group(i)
                lhs = f"({tex(num)})" if any(c in num for c in "+-") else tex(num)
                rhs = f"({tex(den)})" if any(c in den for c in "+-/") else tex(den)
                out.append(f"{lhs} / {rhs}")
            elif name in ("left", "right", "bigl", "bigr", "Bigl", "Bigr", "big", "Big"):
                while i < len(source) and source[i].isspace():
                    i += 1
                if i < len(source) and source[i] == ".":
                    i += 1
            elif name in SYMBOLS:
                out.append(SYMBOLS[name])
            else:
                raise ValueError(f"unsupported TeX command \\{name}")
        elif ch in "_^":
            body, i = group(i + 1)
            tag = "sub" if ch == "_" else "super"
            out.append(f'<{tag} rise="{2.4 if ch == "_" else 4.2}" size="7.8">{tex(body)}</{tag}>')
        elif ch == "{":
            body, i = group(i)
            out.append(tex(body))
        elif ch.isspace():
            i += 1
        elif ch in ("ℓ", "∅"):
            out.append(f'<font face="Sans">{ch}</font>')
            i += 1
        elif ch.isalpha():
            marks = []
            i += 1
            while i < len(source) and "\u0300" <= source[i] <= "\u036f":
                marks.append(source[i])
                i += 1
            out.append(f"<i>{ch}{''.join(marks)}</i>")
        elif ch == "'":
            out.append("′")
            i += 1
        elif ch in "=<>":
            out.append(" " + html.escape(ch) + " ")
            i += 1
        else:
            out.append(html.escape(ch))
            i += 1
    return "".join(out)


def resolve(target):
    if re.match(r"[a-z]+:", target) or target.startswith("#"):
        return target
    return REPOSITORY + posixpath.normpath(posixpath.join("docs", target))


def inline(text):
    tokens = []

    def stash(match):
        part = match.group(0)
        if part.startswith("$") and part.endswith("$") and len(part) > 2:
            rendered = tex(part[1:-1])
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            rendered = f'<font face="Mono" size="9.5">{html.escape(part[1:-1])}</font>'
        else:
            return html.escape(part, quote=False)
        key = f"\x00TOK{len(tokens)}\x00"
        tokens.append((key, rendered))
        return key

    masked = re.sub(r"\$[^$]+\$|`[^`]+`", stash, text)
    masked = html.escape(masked, quote=False)
    masked = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: f'<a href="{resolve(m.group(2))}" color="#135952"><u>{m.group(1)}</u></a>',
        masked,
    )
    masked = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", masked)
    masked = re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<i>\1</i>", masked)
    for key, rendered in tokens:
        masked = masked.replace(key, rendered)
    return masked


def split_table_row(line):
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    cells, buf, in_math, in_code, j = [], [], False, False, 0
    while j < len(text):
        ch = text[j]
        if ch == "\\" and j + 1 < len(text) and text[j + 1] == "|" and not in_math and not in_code:
            buf.append("|")
            j += 2
            continue
        if ch == "`" and not in_math:
            in_code = not in_code
        elif ch == "$" and not in_code:
            in_math = not in_math
        elif ch == "|" and not in_math and not in_code:
            cells.append("".join(buf).strip())
            buf = []
            j += 1
            continue
        buf.append(ch)
        j += 1
    cells.append("".join(buf).strip())
    return cells


def blocks(lines):
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            i += 1
        elif line.startswith("$$"):
            if line.endswith("$$") and len(line) > 4:
                yield "math", line[2:-2].strip()
                i += 1
            else:
                body = [line[2:].strip()] if len(line) > 2 else []
                i += 1
                while i < len(lines) and not lines[i].rstrip().endswith("$$"):
                    body.append(lines[i])
                    i += 1
                if i < len(lines):
                    tail = lines[i].rstrip()[:-2].strip()
                    if tail:
                        body.append(tail)
                    i += 1
                yield "math", " ".join(body)
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(split_table_row(lines[i]))
                i += 1
            yield "table", rows
        elif re.match(r"#{1,4} ", line):
            marks, text = line.split(" ", 1)
            yield "h" + str(len(marks)), text
            i += 1
        elif re.match(r"(\d+\.|[-*]) ", line):
            mark, text = line.split(" ", 1)
            yield "item", (mark if mark[0].isdigit() else "•", text)
            i += 1
        else:
            body = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r"(\||#{1,4} |\$\$|\d+\. |[-*] )", lines[i]):
                body.append(lines[i].strip())
                i += 1
            yield "p", " ".join(body)


def styles():
    body = ParagraphStyle("body", fontName="Serif", fontSize=11, leading=15.4, textColor=INK, spaceAfter=8)
    cell = ParagraphStyle("cell", fontName="Sans", fontSize=8.6, leading=12, textColor=INK)
    return dict(
        body=body, cell=cell,
        title=ParagraphStyle("title", fontName="Sans-Bold", fontSize=23, leading=27, textColor=INK, spaceAfter=12),
        lead=ParagraphStyle("lead", parent=body, fontName="Serif-Bold", spaceAfter=10),
        h2=ParagraphStyle("h2", fontName="Sans-Bold", fontSize=16, leading=20, textColor=ACCENT,
                          spaceBefore=12, spaceAfter=8, keepWithNext=1),
        h3=ParagraphStyle("h3", fontName="Sans-Bold", fontSize=12, leading=16, textColor=ACCENT,
                          spaceBefore=8, spaceAfter=6, keepWithNext=1),
        h4=ParagraphStyle("h4", fontName="Sans-Bold", fontSize=10.5, leading=14.5, textColor=INK,
                          spaceBefore=6, spaceAfter=4, keepWithNext=1),
        item=ParagraphStyle("item", parent=body, leftIndent=24, bulletIndent=8, spaceAfter=6,
                            bulletFontName="Serif", bulletFontSize=11),
        math=ParagraphStyle("math", parent=body, alignment=TA_CENTER, fontSize=11.5, spaceBefore=2, spaceAfter=10),
        head=ParagraphStyle("head", parent=cell, fontName="Sans-Bold", textColor=ACCENT))


def table(rows, sheet, width):
    aligns = [""] * len(rows[0])
    if len(rows) > 1 and all(re.fullmatch(r":?-+:?", cell) for cell in rows[1]):
        aligns = ["right" if cell.endswith(":") and not cell.startswith(":") else "" for cell in rows[1]]
        rows = [rows[0]] + rows[2:]
    plain = [[re.sub(r"\\[A-Za-z]+|[*`${}_^]|\]\([^)]*\)|\[", "", cell) for cell in row] for row in rows]
    weights = [max(10, max(len(row[c]) if c < len(row) else 0 for row in plain)) ** 0.5 for c in range(len(rows[0]))]
    widths = [width * weight / sum(weights) for weight in weights]
    data = []
    for r, row in enumerate(rows):
        base = sheet["head" if r == 0 else "cell"]
        data.append([Paragraph(inline(cell), ParagraphStyle("c", parent=base, alignment=TA_RIGHT) if a else base)
                     for cell, a in zip(row, aligns)])
    grid = Table(data, colWidths=widths, repeatRows=1, spaceBefore=4, spaceAfter=12)
    grid.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HEAD_FILL),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ZEBRA]),
        ("LINEBELOW", (0, -1), (-1, -1), 0.75, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return grid


def story(lines, sheet, width):
    flow, after_title = [], False
    for kind, value in blocks(lines):
        if kind == "h1":
            flow.append(Paragraph(inline(value), sheet["title"]))
        elif kind in ("h2", "h3", "h4"):
            flow.append(Paragraph(inline(value), sheet[kind]))
        elif kind == "math":
            flow.append(Paragraph(tex(value), sheet["math"]))
        elif kind == "table":
            flow.append(table(value, sheet, width))
        elif kind == "item":
            flow.append(Paragraph(inline(value[1]), sheet["item"], bulletText=value[0]))
        else:
            lead = after_title and re.fullmatch(r"\*\*[^*]+\*\*", value)
            flow.append(Paragraph(inline(value.strip("*") if lead else value), sheet["lead" if lead else "body"]))
        after_title = kind == "h1"
    return flow


def build(source, kicker):
    lines = source.read_text(encoding="utf-8").splitlines()
    title = next(line[2:] for line in lines if line.startswith("# "))
    lead = next(line for line in lines if line.startswith("**") and "·" in line).strip("*")
    revision = re.search(r"[Rr]evision ([\d.]+)", lead).group(1)
    date = lead.split("·")[-1].strip()
    page_width, page_height = A4
    sheet = styles()

    def render(total):
        def decorate(canvas, doc):
            canvas.saveState()
            canvas.setFont("Sans", 8)
            canvas.setFillColor(ACCENT)
            canvas.drawString(MARGIN, page_height - 34, f"AGENT EVALUATION   /   {kicker}")
            canvas.drawRightString(page_width - MARGIN, page_height - 34, date)
            canvas.drawString(MARGIN, 27, f"Won Chul Yang   ·   Independent Researcher   ·   Revision {revision}")
            canvas.drawRightString(page_width - MARGIN, 27, f"{doc.page} / {total}")
            canvas.setStrokeColor(RULE)
            canvas.setLineWidth(0.75)
            canvas.line(MARGIN, page_height - 45, page_width - MARGIN, page_height - 45)
            canvas.line(MARGIN, 42, page_width - MARGIN, 42)
            canvas.restoreState()

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN, topMargin=62,
                                bottomMargin=56, title=title, author="Won Chul Yang",
                                invariant=1)
        doc.build(story(lines, sheet, page_width - 2 * MARGIN), onFirstPage=decorate, onLaterPages=decorate)
        return buffer.getvalue(), doc.page

    _, pages = render("?")
    data, _ = render(pages)
    target = source.with_suffix(".pdf")
    target.write_bytes(data)
    return target, pages


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fonts", help="directory containing the DejaVu TrueType files")
    args = parser.parse_args()
    register_fonts(args.fonts)
    for name, kicker in DOCUMENTS.items():
        target, pages = build(HERE / name, kicker)
        print(f"{target.name}: {pages} page(s)")


if __name__ == "__main__":
    main()
