# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Structure checks for replies.py.

These are DEVELOPMENT tests: they pass both before the replies are collected
(placeholders) and after (real replies). They only check the shape of the data,
never the content. Whether all ten real replies are present is checked later
by check.py and the final validation workflow.
"""

import replies


def test_prompt_a_has_five_entries():
    assert len(replies.PROMPT_A) == 5


def test_prompt_b_has_five_entries():
    assert len(replies.PROMPT_B) == 5


def test_every_prompt_a_entry_is_a_string():
    for reply in replies.PROMPT_A:
        assert isinstance(reply, str)


def test_every_prompt_b_entry_is_a_string():
    for reply in replies.PROMPT_B:
        assert isinstance(reply, str)


def test_safety_lists_have_five_entries():
    assert len(replies.SAFETY_A) == 5
    assert len(replies.SAFETY_B) == 5


def test_safety_entries_are_true_false_or_none():
    for decision in replies.SAFETY_A + replies.SAFETY_B:
        assert decision is True or decision is False or decision is None
