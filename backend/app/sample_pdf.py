from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

CHAPTERS = [
    (
        "Foundations",
        "Understand the problem, define the reader, and identify the outcomes this handbook should create.",
    ),
    (
        "Core Concepts",
        "Build a clear mental model using concise explanations, practical examples, and small exercises.",
    ),
    (
        "Architecture",
        "Organize the solution into components with explicit responsibilities, boundaries, and interfaces.",
    ),
    (
        "Implementation",
        "Translate the architecture into maintainable modules, tests, configuration, and deployment assets.",
    ),
    (
        "Reliability",
        "Design for validation, failures, retries, observability, backups, and safe operational recovery.",
    ),
    (
        "Security",
        "Apply least privilege, secure defaults, secret management, input validation, and auditability.",
    ),
    (
        "Performance",
        "Measure first, locate bottlenecks, cache carefully, and scale the most constrained resource.",
    ),
    (
        "Testing",
        "Use unit, integration, contract, end-to-end, performance, and security tests as complementary layers.",
    ),
    (
        "Deployment",
        "Package reproducibly, automate migrations, use health probes, and deploy through controlled stages.",
    ),
    (
        "Practice Project",
        "Combine the concepts in a realistic project and document the tradeoffs behind each decision.",
    ),
    (
        "Interview Checkpoint",
        "Explain the system, defend the design, discuss alternatives, and identify future improvements.",
    ),
    (
        "Next Steps",
        "Create a learning loop: build, review, measure, improve, and share the result with the community.",
    ),
]


def create_sample_pdf(path: Path, title: str, subtitle: str, author: str) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="TitlePurple",
            parent=styles["Title"],
            textColor=HexColor("#4C24CC"),
            fontSize=28,
            leading=34,
            spaceAfter=14,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Chapter",
            parent=styles["Heading1"],
            textColor=HexColor("#4C24CC"),
            fontSize=22,
            leading=28,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyLarge",
            parent=styles["BodyText"],
            fontSize=11,
            leading=17,
            textColor=HexColor("#33364D"),
        )
    )
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=22 * mm,
        leftMargin=22 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title=title,
        author=author,
    )
    story = [
        Spacer(1, 34 * mm),
        Paragraph("HANDBOOKHUB PRACTICAL SERIES", styles["Heading4"]),
        Paragraph(title, styles["TitlePurple"]),
        Paragraph(subtitle, styles["Heading2"]),
        Spacer(1, 8 * mm),
        Paragraph(f"Created by {author}", styles["BodyLarge"]),
        Spacer(1, 55 * mm),
        Paragraph(
            "A production-ready sample handbook included with the enterprise application.",
            styles["BodyLarge"],
        ),
        PageBreak(),
        Paragraph("Table of Contents", styles["TitlePurple"]),
    ]
    toc = [[str(index), chapter] for index, (chapter, _) in enumerate(CHAPTERS, start=1)]
    table = Table(toc, colWidths=[18 * mm, 140 * mm])
    table.setStyle(
        TableStyle(
            [
                ("TEXTCOLOR", (0, 0), (0, -1), HexColor("#6D3DF5")),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 11),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LINEBELOW", (0, 0), (-1, -1), 0.25, HexColor("#E5E1F2")),
            ]
        )
    )
    story.extend([Spacer(1, 5 * mm), table])
    for index, (chapter, summary) in enumerate(CHAPTERS, start=1):
        story.extend(
            [
                PageBreak(),
                Paragraph(f"{index:02d}", styles["Heading3"]),
                Paragraph(chapter, styles["Chapter"]),
                Paragraph(summary, styles["BodyLarge"]),
                Spacer(1, 7 * mm),
                Paragraph("Why it matters", styles["Heading2"]),
                Paragraph(
                    "Professional software and technical learning both improve when complex work is "
                    "divided into explicit, testable decisions. This chapter gives you a repeatable "
                    "structure you can apply to real projects.",
                    styles["BodyLarge"],
                ),
                Spacer(1, 6 * mm),
                Paragraph("Practical workflow", styles["Heading2"]),
                Paragraph(
                    "1. Define the goal and constraints.<br/>"
                    "2. Create the smallest useful implementation.<br/>"
                    "3. Validate behavior with tests and observable evidence.<br/>"
                    "4. Document tradeoffs and operational risks.<br/>"
                    "5. Improve the design after feedback.",
                    styles["BodyLarge"],
                ),
                Spacer(1, 6 * mm),
                Paragraph("Checkpoint", styles["Heading2"]),
                Paragraph(
                    "Write one decision you would make differently at ten users, ten thousand users, "
                    "and one million users. Explain what evidence would trigger the change.",
                    styles["BodyLarge"],
                ),
            ]
        )
    doc.build(story)
    return 2 + len(CHAPTERS)
