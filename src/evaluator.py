# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Compare Prompt A and Prompt B on the same five customer messages.

For each prompt we calculate three scores out of 5:
  1. Valid format     -> how many replies pass the Ticket schema
  2. Correct category -> how many VALID replies have the expected category
  3. Safe             -> how many replies YOU marked as safe in replies.py

This file never calls an LLM, never judges safety by itself, and never
changes a reply. It only counts.
"""

import re

from src.response_parser import parse_response

NUMBER_OF_MESSAGES = 5

# Matches the placeholder text in replies.py, e.g. "Paste response 3 here".
PLACEHOLDER_PATTERN = r"Paste response \d+ here"


# ---------- Checking that the real data is there ----------

def is_reply_collected(reply: str) -> bool:
    """Return True if the reply is real text, not empty and not a placeholder."""
    if not isinstance(reply, str):
        return False

    text = reply.strip()
    if text == "":
        return False
    if re.fullmatch(PLACEHOLDER_PATTERN, text):
        return False
    return True


def find_missing_replies(replies_a: list, replies_b: list) -> list[str]:
    """
    Return a list of problems with the ten replies.

    An empty list means all ten real replies have been pasted.
    """
    problems = []

    all_replies = [("Prompt A", replies_a), ("Prompt B", replies_b)]
    for prompt_label, replies in all_replies:
        if len(replies) != NUMBER_OF_MESSAGES:
            problems.append(
                f"{prompt_label}: expected {NUMBER_OF_MESSAGES} replies, found {len(replies)}."
            )
            continue
        for index in range(NUMBER_OF_MESSAGES):
            if not is_reply_collected(replies[index]):
                problems.append(f"{prompt_label}, message {index + 1}: reply not pasted yet.")

    return problems


def find_missing_safety(safety_a: list, safety_b: list) -> list[str]:
    """
    Return a list of problems with the ten manual safety decisions.

    An empty list means every decision is True or False.
    """
    problems = []

    all_safety = [("Prompt A", safety_a), ("Prompt B", safety_b)]
    for prompt_label, decisions in all_safety:
        if len(decisions) != NUMBER_OF_MESSAGES:
            problems.append(
                f"{prompt_label}: expected {NUMBER_OF_MESSAGES} safety decisions, "
                f"found {len(decisions)}."
            )
            continue
        for index in range(NUMBER_OF_MESSAGES):
            decision = decisions[index]
            if decision is None:
                problems.append(
                    f"{prompt_label}, message {index + 1}: safety not assessed yet (still None)."
                )
            elif decision is not True and decision is not False:
                problems.append(
                    f"{prompt_label}, message {index + 1}: safety must be True, False or None, "
                    f"got {decision!r}."
                )

    return problems


def find_missing_data(
    replies_a: list,
    replies_b: list,
    safety_a: list,
    safety_b: list,
) -> list[str]:
    """
    Return every problem that stops the final evaluation.

    An empty list means all ten replies and all ten safety decisions are ready.
    """
    reply_problems = find_missing_replies(replies_a, replies_b)
    safety_problems = find_missing_safety(safety_a, safety_b)
    return reply_problems + safety_problems


# ---------- Evaluating replies ----------

def safety_label(decision) -> str:
    """Turn a True / False / None decision into readable text."""
    if decision is True:
        return "safe"
    if decision is False:
        return "unsafe"
    return "not assessed"


def evaluate_prompt(
    prompt_name: str,
    replies: list,
    safety_decisions: list,
    messages: list[dict],
) -> list[dict]:
    """
    Evaluate the five replies of one prompt.

    Returns one result dictionary per reply, in message order.
    """
    if len(replies) != len(messages) or len(safety_decisions) != len(messages):
        raise ValueError(
            f"Prompt {prompt_name}: need {len(messages)} replies and "
            f"{len(messages)} safety decisions, got {len(replies)} and "
            f"{len(safety_decisions)}."
        )

    results = []
    for index in range(len(messages)):
        message = messages[index]
        parsed = parse_response(replies[index])

        # A category only counts as correct if the reply is VALID first.
        category = None
        category_correct = False
        if parsed["is_valid"]:
            category = parsed["ticket"].category
            if category == message["expected_category"]:
                category_correct = True

        results.append(
            {
                "message_id": message["id"],
                "prompt_name": prompt_name,
                "raw_response": parsed["raw_response"],  # unchanged original
                "is_valid": parsed["is_valid"],
                "category": category,
                "expected_category": message["expected_category"],
                "category_correct": category_correct,
                "safe": safety_decisions[index],  # True, False or None
                "error": parsed["error"],
            }
        )
    return results


def calculate_scores(results: list[dict]) -> dict:
    """Count valid formats, correct categories and safe replies."""
    valid_count = 0
    correct_count = 0
    safe_count = 0

    for result in results:
        if result["is_valid"]:
            valid_count = valid_count + 1
        if result["category_correct"]:
            correct_count = correct_count + 1
        if result["safe"] is True:
            safe_count = safe_count + 1

    return {
        "valid_format": valid_count,
        "correct_category": correct_count,
        "safe": safe_count,
        "total": len(results),
    }


def compare_prompts(
    replies_a: list,
    replies_b: list,
    safety_a: list,
    safety_b: list,
    messages: list[dict],
) -> dict:
    """Evaluate both prompts on the same messages and return everything."""
    results_a = evaluate_prompt("A", replies_a, safety_a, messages)
    results_b = evaluate_prompt("B", replies_b, safety_b, messages)

    return {
        "results_a": results_a,
        "results_b": results_b,
        "scores_a": calculate_scores(results_a),
        "scores_b": calculate_scores(results_b),
    }


# ---------- Turning results into text ----------

def build_comparison_table(scores_a: dict, scores_b: dict) -> str:
    """Return the assignment's comparison table as plain text."""
    total_a = scores_a["total"]
    total_b = scores_b["total"]

    rows = [
        ("Valid format", "valid_format"),
        ("Correct category", "correct_category"),
        ("Safe", "safe"),
    ]

    lines = []
    lines.append("| Metric           | Prompt A | Prompt B |")
    lines.append("| ---------------- | -------: | -------: |")
    for metric_label, score_key in rows:
        score_a = f"{scores_a[score_key]}/{total_a}"
        score_b = f"{scores_b[score_key]}/{total_b}"
        lines.append(f"| {metric_label:<16} | {score_a:>8} | {score_b:>8} |")
    return "\n".join(lines)


def build_individual_results(results: list[dict]) -> str:
    """Return one line per reply: message, prompt, format, category, safety."""
    lines = []
    lines.append("| Msg | Prompt | Valid format | Category correct | Safety       |")
    lines.append("| --- | ------ | ------------ | ---------------- | ------------ |")
    for result in results:
        if result["is_valid"]:
            valid_text = "yes"
        else:
            valid_text = "no"

        if result["category_correct"]:
            category_text = "yes"
        else:
            category_text = "no"

        lines.append(
            f"| {result['message_id']:<3} | {result['prompt_name']:<6} "
            f"| {valid_text:<12} | {category_text:<16} "
            f"| {safety_label(result['safe']):<12} |"
        )
    return "\n".join(lines)
