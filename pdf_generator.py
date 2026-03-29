"""
PDF Report Generator using reportlab.
Generates a formatted PDF report from agent results.
Saves to data/exports/ and returns the file path.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak,
)

from config import EXPORT_DIR, PDF_TITLE, PDF_AUTHOR

logger = logging.getLogger(__name__)

BRAND_COLOR = colors.HexColor("#1F4E79")
ACCENT_COLOR = colors.HexColor("#2E75B6")
LIGHT_BG = colors.HexColor("#EBF3FB")


def _make_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        "Title2",
        parent=styles["Title"],
        textColor=BRAND_COLOR,
        fontSize=22,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        "Heading2Custom",
        parent=styles["Heading2"],
        textColor=ACCENT_COLOR,
        fontSize=13,
        spaceBefore=12,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        "BodyText2",
        parent=styles["BodyText"],
        fontSize=10,
        leading=14,
    ))
    styles.add(ParagraphStyle(
        "Meta",
        parent=styles["Normal"],
        textColor=colors.grey,
        fontSize=8,
        leading=12,
    ))
    return styles


def generate_report_pdf(
    query: str,
    answer: str,
    sources: Optional[list] = None,
    extra_sections: Optional[dict] = None,
    filename: Optional[str] = None,
) -> str:
    """
    Generate a PDF report.

    Args:
        query: The user's original question.
        answer: The LLM-generated answer.
        sources: List of source dicts from RAG (optional).
        extra_sections: Dict of {section_title: content_str} (optional).
        filename: Output filename (auto-generated if None).

    Returns:
        Absolute path to the generated PDF.
    """
    if filename is None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{ts}.pdf"

    output_path = EXPORT_DIR / filename
    styles = _make_styles()
    story = []

    story.append(Paragraph(PDF_TITLE, styles["Title2"]))
    story.append(HRFlowable(width="100%", thickness=2, color=BRAND_COLOR))
    story.append(Spacer(1, 0.3 * cm))

    now = datetime.now().strftime("%B %d, %Y at %H:%M")
    story.append(Paragraph(f"Generated: {now} | Author: {PDF_AUTHOR}", styles["Meta"]))
    story.append(Spacer(1, 0.6 * cm))

    story.append(Paragraph("Query", styles["Heading2Custom"]))
    story.append(Paragraph(query, styles["BodyText2"]))
    story.append(Spacer(1, 0.4 * cm))

    story.append(Paragraph("Answer", styles["Heading2Custom"]))
    for para in answer.split("\n\n"):
        if para.strip():
            story.append(Paragraph(para.strip(), styles["BodyText2"]))
            story.append(Spacer(1, 0.2 * cm))
    story.append(Spacer(1, 0.4 * cm))

    if sources:
        story.append(Paragraph("Sources", styles["Heading2Custom"]))
        table_data = [["#", "Source", "Page", "Relevance Score"]]
        for i, s in enumerate(sources, 1):
            table_data.append([
                str(i),
                s.get("source", "—"),
                str(s.get("page", "—")),
                f"{s.get('score', 0):.3f}",
            ])

        col_widths = [1 * cm, 8 * cm, 2.5 * cm, 3.5 * cm]
        tbl = Table(table_data, colWidths=col_widths)
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BRAND_COLOR),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
            ("FONTSIZE", (0, 1), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.lightgrey),
            ("ALIGN", (3, 0), (3, -1), "CENTER"),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 0.4 * cm))

    if extra_sections:
        for section_title, content in extra_sections.items():
            story.append(Paragraph(section_title, styles["Heading2Custom"]))
            if isinstance(content, list):
                for item in content:
                    story.append(Paragraph(f"• {item}", styles["BodyText2"]))
            else:
                story.append(Paragraph(str(content), styles["BodyText2"]))
            story.append(Spacer(1, 0.3 * cm))

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=PDF_TITLE,
        author=PDF_AUTHOR,
    )
    doc.build(story)

    logger.info(f"PDF report saved to: {output_path}")
    return str(output_path)
