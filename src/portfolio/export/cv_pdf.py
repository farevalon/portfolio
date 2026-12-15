"""Render the CV from the profile as a PDF (ReportLab), so the download always matches the site."""

import unicodedata
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer

from portfolio.data.models import Person, Profile

ACCENT = colors.HexColor("#13707f")  # the site theme's primary colour


def cv_file_name(person: Person) -> str:
    """Return the download name of the CV, e.g. ``CV_Fernando_Arevalo.pdf`` for "Fernando Arévalo".

    Accents are dropped and anything other than letters, digits and hyphens becomes an underscore, so the name is
    safe on every operating system.
    """
    ascii_name = unicodedata.normalize("NFKD", person.short_name).encode("ascii", "ignore").decode()
    slug = "_".join("".join(ch if ch.isalnum() or ch == "-" else " " for ch in ascii_name).split())
    return f"CV_{slug or 'download'}.pdf"


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=base["BodyText"], fontName="Helvetica", fontSize=9.5, leading=12.5)
    return {
        "name": ParagraphStyle("name", parent=body, fontName="Helvetica-Bold", fontSize=18, leading=22),
        "headline": ParagraphStyle("headline", parent=body, fontSize=11, textColor=ACCENT, leading=15),
        "section": ParagraphStyle(
            "section",
            parent=body,
            fontName="Helvetica-Bold",
            fontSize=11,
            textColor=ACCENT,
            spaceBefore=8,
            spaceAfter=3,
        ),
        "entry": ParagraphStyle("entry", parent=body, fontName="Helvetica-Bold", spaceBefore=4),
        "body": body,
        "small": ParagraphStyle("small", parent=body, fontSize=8.5, textColor=colors.HexColor("#4a5560")),
        "bullet": ParagraphStyle("bullet", parent=body, alignment=TA_LEFT),
    }


def _p(text: str, style: ParagraphStyle) -> Paragraph:
    # ReportLab parses a small XML markup language; escape so profile text can never inject tags.
    return Paragraph(escape(text), style)


def _bullets(items: tuple[str, ...], style: ParagraphStyle) -> ListFlowable:
    return ListFlowable(
        [ListItem(_p(item, style), leftIndent=10) for item in items],
        bulletType="bullet",
        start="•",
        leftIndent=10,
        bulletFontSize=8,
    )


def build_cv_pdf(profile: Profile) -> bytes:
    """Return the CV as PDF bytes. Contains no phone number or e-mail address, like the site."""
    s = _styles()
    person = profile.person
    story: list = [
        _p(person.name, s["name"]),
        _p(person.headline, s["headline"]),
        _p(" | ".join([person.location, *(f"{link.label}: {link.url}" for link in profile.links)]), s["small"]),
        Spacer(1, 4 * mm),
        _p("Profile", s["section"]),
        _p(person.summary, s["body"]),
        _p("Experience", s["section"]),
    ]
    for job in profile.experience:
        story.append(_p(f"{job.role} — {job.organization}, {job.period}", s["entry"]))
        if job.context:
            story.append(_p(job.context, s["small"]))
        if job.bullets:
            story.append(_bullets(job.bullets, s["bullet"]))

    story.append(_p("Teaching", s["section"]))
    story += [_p(f"{t.role} — {t.organization}, {t.period}", s["body"]) for t in profile.teaching]

    story.append(_p("Education", s["section"]))
    story += [_p(f"{e.degree} — {e.institution}, {e.period}", s["body"]) for e in profile.education]

    story.append(_p("Further training", s["section"]))
    for course in profile.training:
        story.append(_p(f"{course.name} — {course.provider}, {course.period}", s["entry"]))
        if course.bullets:
            story.append(_bullets(course.bullets, s["bullet"]))

    story.append(_p("Skills", s["section"]))
    story += [_p(f"{group.area}: {', '.join(group.items)}", s["body"]) for group in profile.skills]

    story.append(_p("Certifications", s["section"]))
    story.append(_p(", ".join(profile.certifications), s["body"]))

    story.append(_p("Research and recognition", s["section"]))
    story += [_p(f"{r.name} — {r.role}, {r.period}", s["body"]) for r in profile.research_projects]
    story += [_p(item, s["body"]) for item in profile.recognition]

    story.append(_p("Languages", s["section"]))
    story.append(_p(", ".join(f"{lang.name} ({lang.level})" for lang in profile.languages), s["body"]))

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"CV — {person.name}",
        author=person.name,
    )
    doc.build(story)
    return buffer.getvalue()
