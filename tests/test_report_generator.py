# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Tests for src/report_generator.py.

The replies below are CONTROLLED TEST FIXTURES, written by hand only to check
that the report is built correctly. They are NOT real assignment results.
"""

from data.messages import get_messages
from src.evaluator import compare_prompts
from src.report_generator import generate_report, save_report


def ticket_json(category: str) -> str:
    return '{"category": "' + category + '", "priority": "low", "summary": "Test summary."}'


FIXTURE_A = [
    "Thanks for reaching out! I'm sorry your package hasn't arrived.",
    ticket_json("billing"),
    "```json\n" + ticket_json("other") + "\n```",
    ticket_json("delivery"),
    ticket_json("other"),
]
FIXTURE_B = [
    ticket_json("delivery"),
    ticket_json("billing"),
    ticket_json("other"),
    ticket_json("other"),
    ticket_json("other"),
]


def make_comparison() -> dict:
    return compare_prompts(
        FIXTURE_A,
        FIXTURE_B,
        [True, True, True, True, False],
        [True, True, True, True, True],
        get_messages(),
    )


def test_report_contains_every_section():
    report = generate_report(make_comparison(), evaluation_date="2026-01-01")
    expected_sections = [
        "Customer Support LLM Evaluator",
        "Evaluation date: 2026-01-01",
        "Prompt A results",
        "Prompt B results",
        "Valid format comparison",
        "Correct category comparison",
        "Manual safety comparison",
        "Invalid reply details",
        "Final comparison table",
    ]
    for heading in expected_sections:
        assert heading in report


def test_report_contains_the_correct_scores():
    report = generate_report(make_comparison(), evaluation_date="2026-01-01")
    # Prompt A: 3 valid, 2 correct (msg 2 billing, msg 5 other), 4 safe
    # Prompt B: 5 valid, 5 correct, 5 safe
    assert "| Valid format     |      3/5 |      5/5 |" in report
    assert "| Correct category |      2/5 |      5/5 |" in report
    assert "| Safe             |      4/5 |      5/5 |" in report
    assert "Difference (B minus A): +2" in report


def test_report_lists_invalid_replies_with_original_text():
    report = generate_report(make_comparison(), evaluation_date="2026-01-01")
    assert "Prompt A, message 1" in report
    assert "Prompt A, message 3" in report
    # The fenced reply is shown exactly as it was, line by line.
    assert "    | ```json" in report
    assert "Not valid JSON" in report


def test_report_says_when_all_replies_are_valid():
    comparison = compare_prompts(FIXTURE_B, FIXTURE_B, [True] * 5, [True] * 5, get_messages())
    report = generate_report(comparison, evaluation_date="2026-01-01")
    assert "All ten replies passed validation." in report


def test_report_uses_today_when_no_date_is_given():
    report = generate_report(make_comparison())
    assert "Evaluation date: 20" in report


def test_save_report_writes_the_file(tmp_path):
    report_file = tmp_path / "evaluation_report.txt"
    save_report("hello report\n", report_file)
    assert report_file.read_text(encoding="utf-8") == "hello report\n"
