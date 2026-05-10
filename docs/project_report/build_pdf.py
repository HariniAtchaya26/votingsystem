"""
Build a single PDF from the chapter markdown files.

Uses reportlab only (no external conversion tools).
Markdown features handled:
  - Headings:   # / ## / ### / ####
  - Bold/italic: **text** and *text*
  - Inline code: `text`
  - Fenced code blocks using 4-space indent (already used in our .md)
  - Regular paragraphs

The chapter files live in the same directory as this script.
The output PDF is written next to them as Biometric_Voting_System_Report.pdf
"""
import os
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                PageBreak, Preformatted, KeepTogether)
from reportlab.lib import colors

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(HERE, "Biometric_Voting_System_Report.pdf")

CHAPTER_FILES = [
    "01_introduction.md",
    "02_literature_survey.md",
    "03_problem_definition.md",
    "04_system_study.md",
    "05_system_requirements.md",
    "06_system_design.md",
    "07_system_implementation.md",
    "08_system_testing.md",
    "09_sample_code.md",
]


# -----------------------------------------------------------------
# Styles
# -----------------------------------------------------------------
styles = getSampleStyleSheet()

STYLE_H1 = ParagraphStyle(
    "H1", parent=styles["Heading1"],
    fontName="Times-Bold", fontSize=20, leading=26,
    spaceBefore=0, spaceAfter=14,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#0B1F3A"),
)

STYLE_H2 = ParagraphStyle(
    "H2", parent=styles["Heading2"],
    fontName="Times-Bold", fontSize=15, leading=20,
    spaceBefore=16, spaceAfter=8,
    textColor=colors.HexColor("#0B1F3A"),
)

STYLE_H3 = ParagraphStyle(
    "H3", parent=styles["Heading3"],
    fontName="Times-Bold", fontSize=13, leading=17,
    spaceBefore=12, spaceAfter=6,
    textColor=colors.HexColor("#1A3A5F"),
)

STYLE_H4 = ParagraphStyle(
    "H4", parent=styles["Heading4"],
    fontName="Times-Bold", fontSize=12, leading=15,
    spaceBefore=10, spaceAfter=4,
    textColor=colors.HexColor("#1A3A5F"),
)

STYLE_BODY = ParagraphStyle(
    "Body", parent=styles["BodyText"],
    fontName="Times-Roman", fontSize=12, leading=17,
    alignment=TA_JUSTIFY,
    spaceAfter=10,
    firstLineIndent=14,
)

STYLE_CODE = ParagraphStyle(
    "Code", parent=styles["Code"],
    fontName="Courier", fontSize=9, leading=11,
    leftIndent=14, rightIndent=0,
    spaceBefore=4, spaceAfter=10,
    textColor=colors.HexColor("#0E1F33"),
    backColor=colors.HexColor("#F2F4F7"),
    borderPadding=6,
)


# -----------------------------------------------------------------
# Inline markdown -> ReportLab mini-HTML
# -----------------------------------------------------------------
def escape_html(text):
    return (text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;"))


def inline_md_to_rlhtml(text):
    text = escape_html(text)
    # Bold: **xxx**
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    # Italic: *xxx*
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    # Inline code: `xxx`
    text = re.sub(
        r"`([^`]+)`",
        r'<font face="Courier" color="#0E1F33">\1</font>',
        text,
    )
    return text


# -----------------------------------------------------------------
# Parser
# -----------------------------------------------------------------
def parse_markdown(md_text):
    """Yield ReportLab flowables for a markdown string."""
    lines = md_text.splitlines()
    i = 0
    buffer_para = []
    code_block_lines = []

    def flush_paragraph():
        if buffer_para:
            text = " ".join(buffer_para).strip()
            if text:
                yield Paragraph(inline_md_to_rlhtml(text), STYLE_BODY)
            buffer_para.clear()

    def flush_code():
        if code_block_lines:
            code = "\n".join(code_block_lines)
            yield Preformatted(code, STYLE_CODE)
            code_block_lines.clear()

    while i < len(lines):
        line = lines[i]

        # Blank line -> end of paragraph
        if not line.strip():
            yield from flush_paragraph()
            yield from flush_code()
            i += 1
            continue

        # Code block = line indented with 4 spaces (that is what our .md uses)
        if line.startswith("    "):
            yield from flush_paragraph()
            code_block_lines.append(line[4:])
            i += 1
            continue
        else:
            yield from flush_code()

        # Headings
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            yield from flush_paragraph()
            level = len(m.group(1))
            title = inline_md_to_rlhtml(m.group(2).strip())
            style = {1: STYLE_H1, 2: STYLE_H2, 3: STYLE_H3,
                     4: STYLE_H4}[level]
            # Chapter headings on a new page
            if level == 1:
                yield PageBreak()
            yield Paragraph(title, style)
            i += 1
            continue

        # Bullet line (rare in our content)
        if line.lstrip().startswith(("- ", "* ")):
            yield from flush_paragraph()
            bullet = line.lstrip()[2:]
            yield Paragraph(
                "&bull;&nbsp;&nbsp;" + inline_md_to_rlhtml(bullet),
                ParagraphStyle("Bul", parent=STYLE_BODY,
                               firstLineIndent=0, leftIndent=16),
            )
            i += 1
            continue

        # Horizontal rule -> spacer
        if re.match(r"^-{3,}$", line.strip()):
            yield from flush_paragraph()
            yield Spacer(1, 6 * mm)
            i += 1
            continue

        # Accumulate into the current paragraph
        buffer_para.append(line.strip())
        i += 1

    yield from flush_paragraph()
    yield from flush_code()


# -----------------------------------------------------------------
# Build
# -----------------------------------------------------------------
def build():
    flowables = []

    # ---- Cover ----
    cover_title_style = ParagraphStyle(
        "Cover", parent=STYLE_H1, fontSize=22, leading=28,
        alignment=TA_CENTER, spaceAfter=20,
    )
    cover_sub_style = ParagraphStyle(
        "CoverSub", parent=STYLE_BODY, fontSize=13, leading=18,
        alignment=TA_CENTER, firstLineIndent=0, spaceAfter=6,
    )

    flowables.append(Spacer(1, 40 * mm))
    flowables.append(Paragraph(
        "SECURE BIOMETRIC VOTING SYSTEM<br/>"
        "WITH DUAL AUTHENTICATION AND<br/>"
        "BLOCKCHAIN VOTE LEDGER",
        cover_title_style))
    flowables.append(Spacer(1, 14 * mm))
    flowables.append(Paragraph("A PROJECT REPORT", cover_sub_style))
    flowables.append(Spacer(1, 10 * mm))
    flowables.append(Paragraph(
        "Face Recognition  &bull;  R307 Fingerprint Sensor  &bull;  "
        "AES-256 &bull; SHA-256  &bull;  Blockchain-Style Ledger",
        cover_sub_style))
    flowables.append(Spacer(1, 22 * mm))
    flowables.append(Paragraph(
        "Department of Computer Science &amp; Engineering",
        cover_sub_style))

    # ---- Chapters ----
    for fname in CHAPTER_FILES:
        fpath = os.path.join(HERE, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            text = f.read()
        for fl in parse_markdown(text):
            flowables.append(fl)

    doc = SimpleDocTemplate(
        OUTPUT, pagesize=A4,
        leftMargin=22 * mm, rightMargin=22 * mm,
        topMargin=22 * mm, bottomMargin=22 * mm,
        title="Secure Biometric Voting System - Project Report",
        author="Project Team",
    )

    def footer(canvas, doc_):
        canvas.saveState()
        canvas.setFont("Times-Italic", 9)
        canvas.setFillColor(colors.HexColor("#4B5563"))
        canvas.drawCentredString(
            A4[0] / 2.0, 12 * mm,
            f"Biometric Voting System  -  Project Report  -  Page {doc_.page}")
        canvas.restoreState()

    doc.build(flowables, onFirstPage=footer, onLaterPages=footer)
    print(f"[OK] PDF written: {OUTPUT}")
    print(f"     Size       : {os.path.getsize(OUTPUT)} bytes")


if __name__ == "__main__":
    build()
