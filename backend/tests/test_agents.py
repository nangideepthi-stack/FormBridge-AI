import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agents.gap_finder import find_gaps


def test_gap_finder_detects_empty_required_field_and_invalid_email():
    fields = [
        {"label": "Applicant Name", "value": "", "is_required": True},
        {"label": "Email Address", "value": "invalid-email", "is_required": True},
        {"label": "PIN Code", "value": "123", "is_required": True},
    ]
    gaps = find_gaps(fields)
    assert any(gap["field_name"] == "Applicant Name" for gap in gaps)
    assert any("email" in gap["issue"].lower() for gap in gaps)
    assert any("PIN" in gap["issue"] for gap in gaps)
