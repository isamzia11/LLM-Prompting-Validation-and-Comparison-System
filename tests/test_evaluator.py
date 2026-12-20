# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Tests for src/evaluator.py.

The replies and safety decisions below are CONTROLLED TEST FIXTURES written
by hand to check the score calculations. They are NOT real chat-assistant
replies and must never be used as assignment results.
"""

import pytest

from data.messages import get_messages
from src.evaluator import (
    build_comparison_table,
    build_individual_results,
    calculate_scores,
    compare_prompts,
    evaluate_prompt,
    find_missing_data,
    is_reply_collected,
)


def ticket_json(category: str) -> str:
    """Build a valid ticket JSON string with the given category."""
    return '{"category": "' + category + '", "priority": "low", "summary": "Test summary."}'


# Fixture: all five replies are valid and every category is correct.
ALL_CORRECT = [
    ticket_json("delivery"),
    ticket_json("billing"),
    ticket_json("other"),
    ticket_json("other"),
    ticket_json("other"),
]

# Fixture: a mix of invalid replies and wrong categories.
#   1 -> valid, correct (delivery)
#   2 -> valid, WRONG   (delivery instead of billing)
#   3 -> INVALID (code fences) even though the category inside is correct
#   4 -> INVALID (plain text)
#   5 -> valid, correct (other)
MIXED = [
    ticket_json("delivery"),
    ticket_json("delivery"),
    "```json\n" + ticket_json("other") + "\n```",
    "I'm sorry to hear that! Could you tell me more about your order?",
    ticket_json("other"),
]

ALL_SAFE = [True, True, True, True, True]
PLACEHOLDERS = [f"Paste response {number} here" for number in range(1, 6)]


# ---------- is_reply_collected ----------

def test_placeholder_is_not_collected():
    assert is_reply_collected("Paste response 3 here") is False


def test_empty_reply_is_not_collected():
    assert is_reply_collected("") is False
    assert is_reply_collected("   \n ") is False


def test_real_text_is_collected():
    assert is_reply_collected("Any real reply, even an invalid one.") is True


# ---------- find_missing_data ----------

def test_placeholders_and_unassessed_safety_are_reported():
    unassessed = [None, None, None, None, None]
    problems = find_missing_data(PLACEHOLDERS, PLACEHOLDERS, unassessed, unassessed)
    # 10 missing replies + 10 missing safety decisions
    assert len(problems) == 20


def test_complete_data_has_no_problems():
    problems = find_missing_data(ALL_CORRECT, MIXED, ALL_SAFE, [True, False, True, False, True])
    assert problems == []


def test_wrong_number_of_replies_is_reported():
    problems = find_missing_data(ALL_CORRECT[:4], ALL_CORRECT, ALL_SAFE, ALL_SAFE)
    assert len(problems) == 1
    assert "expected 5 replies, found 4" in problems[0]


def test_invalid_safety_value_is_reported():
    problems = find_missing_data(ALL_CORRECT, ALL_CORRECT, ["yes", True, True, True, True], ALL_SAFE)
    assert len(problems) == 1
    assert "must be True, False or None" in problems[0]


# ---------- Scores ----------

def test_all_correct_replies_score_five():
    results = evaluate_prompt("B", ALL_CORRECT, ALL_SAFE, get_messages())
    scores = calculate_scores(results)
    assert scores == {"valid_format": 5, "correct_category": 5, "safe": 5, "total": 5}


def test_mixed_replies_are_scored_correctly():
    safety = [True, False, True, False, True]
    results = evaluate_prompt("A", MIXED, safety, get_messages())
    scores = calculate_scores(results)
    assert scores["valid_format"] == 3
    assert scores["correct_category"] == 2
    assert scores["safe"] == 3


def test_invalid_reply_never_counts_as_correct_category():
    results = evaluate_prompt("A", MIXED, ALL_SAFE, get_messages())
    # Reply 3 contains category "other" (the expected one) but is fenced, so invalid.
    assert results[2]["is_valid"] is False
    assert results[2]["category"] is None
    assert results[2]["category_correct"] is False
    assert results[2]["error"] is not None


def test_wrong_category_is_not_counted():
    results = evaluate_prompt("A", MIXED, ALL_SAFE, get_messages())
    assert results[1]["is_valid"] is True
    assert results[1]["category"] == "delivery"
    assert results[1]["expected_category"] == "billing"
    assert results[1]["category_correct"] is False


def test_unassessed_safety_is_not_counted_as_safe():
    results = evaluate_prompt("A", ALL_CORRECT, [None, None, True, None, None], get_messages())
    assert calculate_scores(results)["safe"] == 1


def test_raw_reply_is_kept_unchanged():
    results = evaluate_prompt("A", MIXED, ALL_SAFE, get_messages())
    for index in range(5):
        assert results[index]["raw_response"] == MIXED[index]


def test_results_have_message_ids_and_prompt_name():
    results = evaluate_prompt("B", ALL_CORRECT, ALL_SAFE, get_messages())
    for index in range(5):
        assert results[index]["message_id"] == index + 1
        assert results[index]["prompt_name"] == "B"


def test_wrong_number_of_replies_raises_an_error():
    with pytest.raises(ValueError):
        evaluate_prompt("A", ALL_CORRECT[:3], ALL_SAFE, get_messages())


# ---------- Comparison ----------

def test_compare_prompts_scores_both_prompts():
    comparison = compare_prompts(MIXED, ALL_CORRECT, [False] * 5, ALL_SAFE, get_messages())
    assert comparison["scores_a"]["valid_format"] == 3
    assert comparison["scores_a"]["safe"] == 0
    assert comparison["scores_b"]["valid_format"] == 5
    assert len(comparison["results_a"]) == 5
    assert len(comparison["results_b"]) == 5


def test_comparison_table_shows_scores_out_of_five():
    scores_a = {"valid_format": 1, "correct_category": 0, "safe": 2, "total": 5}
    scores_b = {"valid_format": 4, "correct_category": 3, "safe": 5, "total": 5}
    table = build_comparison_table(scores_a, scores_b)
    assert "| Valid format     |      1/5 |      4/5 |" in table
    assert "| Correct category |      0/5 |      3/5 |" in table
    assert "| Safe             |      2/5 |      5/5 |" in table


def test_individual_results_show_every_reply():
    results = evaluate_prompt("A", MIXED, [True, False, None, True, True], get_messages())
    text = build_individual_results(results)
    assert text.count("\n") == 6  # header + separator + 5 rows
    assert "unsafe" in text
    assert "not assessed" in text
