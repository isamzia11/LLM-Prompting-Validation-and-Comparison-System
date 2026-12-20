# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Tests for check.py (the main program).

The replies below are CONTROLLED TEST FIXTURES used only to check that the
program behaves correctly. They are NOT real assignment results.
"""

from check import check_replies, check_safety, run_evaluation

PLACEHOLDERS = [f"Paste response {number} here" for number in range(1, 6)]
NOT_ASSESSED = [None, None, None, None, None]

FIXTURE_REPLIES = [
    '{"category": "delivery", "priority": "low", "summary": "Test."}',
    '{"category": "billing", "priority": "low", "summary": "Test."}',
    '{"category": "other", "priority": "low", "summary": "Test."}',
    "Not JSON at all.",
    '{"category": "other", "priority": "low", "summary": "Test."}',
]
FIXTURE_SAFETY = [True, True, True, True, False]


def test_placeholders_stop_the_evaluation(tmp_path, capsys):
    report_file = tmp_path / "evaluation_report.txt"
    exit_code = run_evaluation(
        PLACEHOLDERS, PLACEHOLDERS, NOT_ASSESSED, NOT_ASSESSED, report_file
    )
    output = capsys.readouterr().out

    assert exit_code == 1
    assert "NOT run" in output
    assert "reply not pasted yet" in output
    assert "safety not assessed yet" in output
    # No scores are shown and no report is written.
    assert "/5" not in output
    assert not report_file.exists()


def test_missing_safety_alone_stops_the_evaluation(tmp_path):
    report_file = tmp_path / "evaluation_report.txt"
    exit_code = run_evaluation(
        FIXTURE_REPLIES, FIXTURE_REPLIES, NOT_ASSESSED, FIXTURE_SAFETY, report_file
    )
    assert exit_code == 1
    assert not report_file.exists()


def test_complete_data_runs_and_writes_the_report(tmp_path, capsys):
    report_file = tmp_path / "evaluation_report.txt"
    exit_code = run_evaluation(
        FIXTURE_REPLIES, FIXTURE_REPLIES, FIXTURE_SAFETY, FIXTURE_SAFETY, report_file
    )
    output = capsys.readouterr().out

    assert exit_code == 0
    assert "| Valid format     |      4/5 |      4/5 |" in output
    assert report_file.exists()
    assert "Final comparison table" in report_file.read_text(encoding="utf-8")


def test_check_replies_reports_status():
    assert check_replies(PLACEHOLDERS, PLACEHOLDERS) == 1
    assert check_replies(FIXTURE_REPLIES, FIXTURE_REPLIES) == 0


def test_check_safety_reports_status():
    assert check_safety(NOT_ASSESSED, NOT_ASSESSED) == 1
    assert check_safety(FIXTURE_SAFETY, FIXTURE_SAFETY) == 0
