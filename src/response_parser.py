# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Turn one raw chat-assistant reply into a validated Ticket, or a clear error.

Important rules (from the assignment):
  - The raw reply is used exactly as it was pasted. We never repair it.
  - Code fences (```) are NOT removed. A fenced reply is invalid.
  - JSON is NOT dug out of a longer explanation. Extra text means invalid.
  - The original reply is kept unchanged in the result, for the report.

Only standard JSON whitespace (spaces or new lines around the object) is
allowed, because that is still a plain JSON object with no other text.
"""

from pydantic import ValidationError

from src.schemas import Ticket


def format_validation_error(error: ValidationError) -> str:
    """
    Turn a Pydantic ValidationError into short, readable lines.

    Example output:
        Not valid JSON: expected value at line 1 column 1
        category: Input should be 'billing', 'delivery' or 'other'
    """
    lines = []
    for problem in error.errors():
        if problem["type"] == "json_invalid":
            # The reply could not even be read as JSON.
            lines.append("Not valid JSON: " + problem["ctx"]["error"])
        elif len(problem["loc"]) == 0:
            # The problem is with the whole reply, e.g. it is a list, not an object.
            lines.append("Whole reply: " + problem["msg"])
        else:
            # The problem is with one field, e.g. "category".
            field_name = ".".join(str(part) for part in problem["loc"])
            lines.append(field_name + ": " + problem["msg"])
    return "\n".join(lines)


def parse_response(raw_response: str) -> dict:
    """
    Validate one raw reply with the Ticket model.

    Returns a dictionary with four keys:
        raw_response -> the original reply, unchanged
        is_valid     -> True if the reply is a valid ticket, otherwise False
        ticket       -> the Ticket object if valid, otherwise None
        error        -> None if valid, otherwise a readable error message
    """
    result = {
        "raw_response": raw_response,
        "is_valid": False,
        "ticket": None,
        "error": None,
    }

    # A reply must be text. This protects against mistakes in replies.py.
    if not isinstance(raw_response, str):
        result["error"] = "Reply must be text (a string), got " + type(raw_response).__name__
        return result

    # model_validate_json parses the JSON AND checks the Ticket rules in one step.
    try:
        ticket = Ticket.model_validate_json(raw_response)
    except ValidationError as error:
        result["error"] = format_validation_error(error)
        return result

    result["is_valid"] = True
    result["ticket"] = ticket
    return result
