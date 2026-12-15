import dataclasses

from portfolio.data.profile import load_profile
from portfolio.export.cv_pdf import build_cv_pdf


def test_build_cv_pdf_returns_a_pdf():
    pdf = build_cv_pdf(load_profile())

    assert pdf.startswith(b"%PDF-")
    assert len(pdf) > 2000


def test_build_cv_pdf_escapes_markup_in_profile_text():
    profile = load_profile()
    person = dataclasses.replace(profile.person, summary="<b>unclosed & <font color='red'>injected")
    # ReportLab raises on malformed markup; escaping makes this plain text.
    assert build_cv_pdf(dataclasses.replace(profile, person=person)).startswith(b"%PDF-")
