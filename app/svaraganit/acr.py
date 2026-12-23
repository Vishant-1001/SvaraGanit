"""Accessibility conformance self-report for IS 17802.

The JSON layout is this project's own. IS 17802 does not define a JSON format, and this is a self-assessment, not a certificate.
Automated evidence alone is never reported as full support for criteria that need a person with a screen reader.
"""

from __future__ import annotations

from datetime import datetime, timezone

from .models import IS17802ConformanceReport, IS17802CriterionStatus

_ROWS = [
    ("9.1.1.1", "WCAG 2.2 SC 1.1.1 Non-text Content", "Text alternatives for equations, circuits, triangles and tables", "Supports", "tests/frontend, axe-core",
     "Equations have a spoken tree and MathML; diagrams have a component list with their verification tier."),
    ("9.1.3.1", "WCAG 2.2 SC 1.3.1 Info and Relationships", "Header relationships in data tables", "Supports", "tests/frontend, axe-core", "Native tables with scoped headers; explorer announces the full header path."),
    ("9.1.4.1", "WCAG 2.2 SC 1.4.1 Use of Colour", "Status shown by words and shape as well as colour", "Supports", "tests/frontend", "Every step status and tier has a text label."),
    ("9.1.4.3", "WCAG 2.2 SC 1.4.3 Contrast (Minimum)", "Contrast in all themes", "Supports", "axe-core on every screen in three themes", ""),
    ("9.1.4.10", "WCAG 2.2 SC 1.4.10 Reflow", "Single column at 320 CSS pixels", "Supports", "tests/frontend at 320 px (equal to 400% of 1280 px)", "Wide data tables scroll inside their own region, which the criterion permits."),
    ("9.2.1.1", "WCAG 2.2 SC 2.1.1 Keyboard", "All tasks without a pointer or microphone", "Supports", "tests/frontend keyboard-only derivation", ""),
    ("9.2.4.7", "WCAG 2.2 SC 2.4.7 Focus Visible", "Visible focus and logical focus movement", "Supports", "tests/frontend", ""),
    ("9.2.5.8", "WCAG 2.2 SC 2.5.8 Target Size (Minimum)", "Large touch targets", "Supports", "tests/frontend measures every control", "Buttons and fields are at least 44 CSS pixels high."),
    ("9.3.1.1", "WCAG 2.2 SC 3.1.1 / 3.1.2 Language", "Language of page and parts in Hindi, Tamil and English", "Supports", "tests/frontend", "Translations have not been reviewed by professional translators."),
    ("9.4.1.3", "WCAG 2.2 SC 4.1.3 Status Messages", "Polite live region; speech output off by default", "Partially Supports", "tests/frontend DOM checks", "Announcement wording and timing have not been confirmed with a real screen reader."),
    ("Assistive technology", "Interoperability", "Android TalkBack and Windows NVDA", "Not Evaluated", "None", "Neither screen reader was available where this version was built."),
    ("User evaluation", "Usability", "Use by blind and low-vision learners", "Not Evaluated", "None", "No learner has evaluated this version."),
]


def generate_is17802_acr_report() -> IS17802ConformanceReport:
    return IS17802ConformanceReport(
        generated_at_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        evaluation_scope="Self-assessment of the SvaraGanit v5 web application from automated tests. Not a certificate and not reviewed by a third party.",
        criteria=[IS17802CriterionStatus(clause_id=c if not c[0].isdigit() else f"IS 17802 (Part 1) clause {c}", wcag_mapping=w, title=t, conformance_level=lv, verification_method=m, notes=n) for c, w, t, lv, m, n in _ROWS])  # type: ignore[arg-type]
