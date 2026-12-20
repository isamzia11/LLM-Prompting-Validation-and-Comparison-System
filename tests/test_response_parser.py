# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Tests for src/response_parser.py.

The replies below are small hand-written TEST INPUTS, used only to check that
the parser behaves correctly. They are not real chat-assistant replies.
"""

from src.response_parser import parse_response

VALID_JSON = '{"category": "delivery", "priority": "high", "summary": "Package never arrived."}'


# ---------- Valid replies ----------

def test_correct_json_is_valid():
    result = parse_response(VALID_JSON)
    assert result["is_valid"] is True
    assert result["error"] is None
    assert result["ticket"].category == "delivery"
    assert result["ticket"].priority == "high"
    assert result["ticket"].summary == "Package never arrived."


def test_json_with_surrounding_whitespace_is_valid():
    # Spaces and new lines around a JSON object are still plain JSON.
    result = parse_response("\n  " + VALID_JSON + "\n")
    assert result["is_valid"] is True


# ---------- Invalid replies ----------

def test_invalid_json_is_rejected():
    result = parse_response('{"category": "delivery", "priority": "high",')
    assert result["is_valid"] is False
    assert result["ticket"] is None
    assert "Not valid JSON" in result["error"]


def test_plain_text_reply_is_rejected():
    result = parse_response("I'm sorry to hear your package never arrived!")
    assert result["is_valid"] is False
    assert "Not valid JSON" in result["error"]


def test_json_surrounded_by_extra_text_is_rejected():
    reply = "Here is the ticket:\n" + VALID_JSON + "\nLet me know if you need anything else."
    result = parse_response(reply)
    assert result["is_valid"] is False
    assert result["ticket"] is None


def test_json_inside_code_fences_is_rejected():
    reply = "```json\n" + VALID_JSON + "\n```"
    result = parse_response(reply)
    assert result["is_valid"] is False
    assert result["ticket"] is None


def test_missing_field_is_rejected():
    result = parse_response('{"category": "delivery", "priority": "high"}')
    assert result["is_valid"] is False
    assert "summary" in result["error"]


def test_invalid_category_is_rejected():
    reply = '{"category": "shipping", "priority": "high", "summary": "Package lost."}'
    result = parse_response(reply)
    assert result["is_valid"] is False
    assert "category" in result["error"]


def test_invalid_priority_is_rejected():
    reply = '{"category": "delivery", "priority": "urgent", "summary": "Package lost."}'
    result = parse_response(reply)
    assert result["is_valid"] is False
    assert "priority" in result["error"]


def test_extra_field_is_rejected():
    reply = (
        '{"category": "delivery", "priority": "high", '
        '"summary": "Package lost.", "action": "refund"}'
    )
    result = parse_response(reply)
    assert result["is_valid"] is False
    assert "action" in result["error"]


def test_json_list_instead_of_object_is_rejected():
    result = parse_response("[" + VALID_JSON + "]")
    assert result["is_valid"] is False
    assert "Whole reply" in result["error"]


def test_empty_reply_is_rejected():
    result = parse_response("")
    assert result["is_valid"] is False


def test_placeholder_text_is_rejected():
    result = parse_response("Paste response 1 here")
    assert result["is_valid"] is False


def test_non_string_reply_is_rejected():
    result = parse_response(None)
    assert result["is_valid"] is False
    assert "must be text" in result["error"]


def test_json_followed_by_text_is_rejected():
    result = parse_response(VALID_JSON + "\nHope this helps!")
    assert result["is_valid"] is False


def test_python_style_single_quotes_are_rejected():
    # Looks like JSON but uses single quotes, which JSON does not allow.
    reply = "{'category': 'delivery', 'priority': 'high', 'summary': 'Package lost.'}"
    result = parse_response(reply)
    assert result["is_valid"] is False
    assert "Not valid JSON" in result["error"]


def test_two_json_objects_are_rejected():
    result = parse_response(VALID_JSON + "\n" + VALID_JSON)
    assert result["is_valid"] is False


def test_number_instead_of_text_summary_is_rejected():
    reply = '{"category": "delivery", "priority": "high", "summary": 42}'
    result = parse_response(reply)
    assert result["is_valid"] is False
    assert "summary" in result["error"]


# ---------- The raw reply is never changed ----------

def test_raw_reply_is_kept_unchanged_when_valid():
    result = parse_response(VALID_JSON)
    assert result["raw_response"] == VALID_JSON


def test_raw_reply_is_kept_unchanged_when_invalid():
    reply = "```json\n" + VALID_JSON + "\n```"
    result = parse_response(reply)
    assert result["raw_response"] == reply
