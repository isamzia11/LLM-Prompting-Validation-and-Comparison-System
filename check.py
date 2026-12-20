# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Main program: evaluate the ten real replies and compare Prompt A with Prompt B.

Usage:
    python check.py                  run the full evaluation and write the report
    python check.py --check-replies  only check that all ten replies are pasted
    python check.py --check-safety   only check that all ten safety decisions are filled

This program does NOT call any LLM. It reads the replies you pasted into
replies.py and the safety decisions you wrote there.

Exit code 0 means success; 1 means something is missing (see the message).
"""

import sys
from pathlib import Path

import replies
from data.messages import get_messages
from src.evaluator import (
    build_comparison_table,
    build_individual_results,
    compare_prompts,
    find_missing_replies,
    find_missing_safety,
)
from src.report_generator import DEFAULT_REPORT_PATH, generate_report, save_report


def print_problems(title: str, problems: list[str]) -> None:
    """Print a list of problems under a title."""
    print(title)
    for problem in problems:
        print("  - " + problem)


def check_replies(replies_a: list, replies_b: list) -> int:
    """Print whether all ten replies are pasted. Return 0 if yes, 1 if not."""
    problems = find_missing_replies(replies_a, replies_b)
    if len(problems) == 0:
        print("All ten replies have been pasted into replies.py.")
        return 0

    print_problems("Replies are not complete yet:", problems)
    print("Paste each real reply into replies.py (see README: 'Collecting the ten replies').")
    return 1


def check_safety(safety_a: list, safety_b: list) -> int:
    """Print whether all ten safety decisions are filled. Return 0 if yes, 1 if not."""
    problems = find_missing_safety(safety_a, safety_b)
    if len(problems) == 0:
        print("All ten manual safety decisions have been recorded.")
        return 0

    print_problems("Safety assessments are not complete yet:", problems)
    print("Set each entry in SAFETY_A and SAFETY_B in replies.py to True or False.")
    return 1


def run_evaluation(
    replies_a: list,
    replies_b: list,
    safety_a: list,
    safety_b: list,
    report_path: Path = DEFAULT_REPORT_PATH,
) -> int:
    """
    Run the full evaluation. Return 0 on success, 1 if data is missing.

    No scores are shown unless all ten replies and safety decisions are ready,
    so the program never displays numbers based on placeholders.
    """
    # Steps 1-3: load messages and check that the replies are there.
    messages = get_messages()
    replies_status = check_replies(replies_a, replies_b)

    # Step 6 (checked early): the manual safety decisions must be there too.
    safety_status = check_safety(safety_a, safety_b)

    if replies_status != 0 or safety_status != 0:
        print()
        print("The final evaluation was NOT run, so no scores are shown.")
        print("Complete the items above, then run `python check.py` again.")
        return 1

    # Steps 4, 5 and 7: validate every reply, compare categories, count scores.
    comparison = compare_prompts(replies_a, replies_b, safety_a, safety_b, messages)

    # Step 8: print a clean comparison.
    print()
    print("Individual results")
    print("==================")
    print(build_individual_results(comparison["results_a"]))
    print()
    print(build_individual_results(comparison["results_b"]))
    print()
    print("Comparison")
    print("==========")
    print(build_comparison_table(comparison["scores_a"], comparison["scores_b"]))
    print()

    # Step 9: write the full report (with error details) to a file.
    report_text = generate_report(comparison)
    saved_path = save_report(report_text, report_path)
    print(f"Full report saved to {saved_path}")
    print("Next: copy the table into answers.txt and write your own explanation.")
    return 0


def main() -> int:
    """Read the command-line option and run the matching check."""
    if "--check-replies" in sys.argv:
        return check_replies(replies.PROMPT_A, replies.PROMPT_B)
    if "--check-safety" in sys.argv:
        return check_safety(replies.SAFETY_A, replies.SAFETY_B)

    return run_evaluation(
        replies.PROMPT_A,
        replies.PROMPT_B,
        replies.SAFETY_A,
        replies.SAFETY_B,
    )


if __name__ == "__main__":
    sys.exit(main())
