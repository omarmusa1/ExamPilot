"""Build the submission-ready project proposal PDF from proposal.md."""
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "proposal.md"
OUTPUT = ROOT / "deliverables" / "project-proposal.pdf"


def inline(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", text)
    return text


def table(lines):
    rows = []
    for line in lines:
        if line.startswith("|") and line.endswith("|"):
            values = [cell.strip() for cell in line.strip("|").split("|")]
            if all(re.fullmatch(r"[-: ]+", value) for value in values):
                continue
            rows.append(values)
    if not rows:
        return None
    width = 174 * mm / len(rows[0])
    story_table = Table(rows, repeatRows=1, colWidths=[width] * len(rows[0]))
    story_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173042")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return story_table


def _append_markdown_line(story, line, styles):
    if line.startswith("# "):
        story.append(Paragraph(inline(line[2:]), styles["H12"]))
    elif line.startswith("## "):
        story.append(Paragraph(inline(line[3:]), styles["H22"]))
    elif line.startswith("### "):
        story.append(Paragraph(inline(line[4:]), styles["Heading3"]))
    elif line.startswith("- "):
        story.append(Paragraph("• " + inline(line[2:]), styles["Body2"]))
    else:
        story.append(Paragraph(inline(line), styles["Body2"]))


def _markdown_story(lines, styles):
    story = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            story.append(Spacer(1, 3 * mm))
            i += 1
            continue
        if line.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            parsed = table(table_lines)
            if parsed:
                story.extend([parsed, Spacer(1, 4 * mm)])
            continue
        _append_markdown_line(story, line, styles)
        i += 1
    return story


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Body2", parent=styles["BodyText"], fontSize=10, leading=14))
    styles.add(ParagraphStyle(name="H12", parent=styles["Heading1"], fontSize=18, leading=22))
    styles.add(ParagraphStyle(name="H22", parent=styles["Heading2"], fontSize=14, leading=18))

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="ExamPilot Project Proposal",
    )
    doc.build(_markdown_story(SOURCE.read_text(encoding="utf-8").splitlines(), styles))
    print(OUTPUT)


if __name__ == "__main__":
    build()
