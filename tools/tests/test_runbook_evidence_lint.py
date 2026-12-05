from tools.runbook_evidence_lint import check


def test_missing_evidence_section():
    assert check("# RB\nsome text", strict=True)


def test_valid_reference():
    assert check("# RB\n## Evidence\n- INC-007 screenshot\n", strict=True) == []


def test_pending_allowed_only_when_not_strict():
    text = "# RB\n## Evidence\n- PEND-002 scratch log\n"
    assert check(text, strict=False) == []
    assert check(text, strict=True)


def test_reference_outside_evidence_section_does_not_count():
    text = "# RB\n## Procedure\nSee INC-007\n## Evidence\n- nothing yet\n"
    assert check(text, strict=True)
