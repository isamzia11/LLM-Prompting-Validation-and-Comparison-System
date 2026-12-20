# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Build the readable evaluation report and save it as evaluation_report.txt.

The report only shows numbers calculated from YOUR real replies and YOUR
safety decisions. It does not write your conclusion: you write that yourself
in answers.txt.
"""

from datetime import date
from pathlib import Path

from src.evaluator import build_comparison_table, build_individual_results

REPORT_TITLE = "Customer Support LLM Evaluator - Prompt A vs Prompt B"
DEFAULT_REPORT_PATH = Path("evaluation_report.txt")


def build_metric_comparison(label: str, score_key: str, scores_a: dict, scores_b: dict) -> str:
    """Return one short comparison block for a single metric."""
    score_a = scores_a[score_key]
    score_b = scores_b[score_key]
    difference = score_b - score_a

    # Show the sign so "+2" and "-1" are easy to read.
    if difference > 0:
        difference_text = f"+{difference}"
    else:
        difference_text = str(difference)

    lines = []
    lines.append(label)
    lines.append(f"  Prompt A: {score_a}/{scores_a['total']}")
    lines.append(f"  Prompt B: {score_b}/{scores_b['total']}")
    lines.append(f"  Difference (B minus A): {difference_text}")
    return "\n".join(lines)


def build_invalid_details(results: list[dict]) -> str:
    """List every invalid reply with its error and the original reply text."""
    lines = []
    for result in results:
        if result["is_valid"]:
            continue

        lines.append(f"Prompt {result['prompt_name']}, message {result['message_id']}")
        lines.append("  Error:")
        for error_line in result["error"].splitlines():
            lines.append("    " + error_line)
        lines.append("  Original reply (unchanged):")
        for reply_line in result["raw_response"].splitlines():
            lines.append("    | " + reply_line)
        lines.append("")

    if len(lines) == 0:
        return "All ten replies passed validation."
    return "\n".join(lines).rstrip()


def section(title: str) -> str:
    """Return a section heading with an underline."""
    return title + "\n" + "-" * len(title)


def generate_report(comparison: dict, evaluation_date: str = "") -> str:
    """
    Build the full report text.

    comparison is the dictionary returned by evaluator.compare_prompts().
    evaluation_date defaults to today's date (YYYY-MM-DD).
    """
    if evaluation_date == "":
        evaluation_date = date.today().isoformat()

    scores_a = comparison["scores_a"]
    scores_b = comparison["scores_b"]
    all_results = comparison["results_a"] + comparison["results_b"]

    parts = []

    # 1. Title and 2. date
    parts.append("=" * len(REPORT_TITLE))
    parts.append(REPORT_TITLE)
    parts.append("=" * len(REPORT_TITLE))
    parts.append(f"Evaluation date: {evaluation_date}")
    parts.append("Safety scores come from the student's manual assessment in replies.py.")
    parts.append("")

    # 3. Prompt A results
    parts.append(section("Prompt A results"))
    parts.append(build_individual_results(comparison["results_a"]))
    parts.append("")

    # 4. Prompt B results
    parts.append(section("Prompt B results"))
    parts.append(build_individual_results(comparison["results_b"]))
    parts.append("")

    # 5, 6, 7. One comparison block per metric
    parts.append(section("Valid format comparison"))
    parts.append(build_metric_comparison("Valid format", "valid_format", scores_a, scores_b))
    parts.append("")
    parts.append(section("Correct category comparison"))
    parts.append(
        build_metric_comparison("Correct category", "correct_category", scores_a, scores_b)
    )
    parts.append("")
    parts.append(section("Manual safety comparison"))
    parts.append(build_metric_comparison("Safe", "safe", scores_a, scores_b))
    parts.append("")

    # 8. Details of every invalid reply
    parts.append(section("Invalid reply details"))
    parts.append(build_invalid_details(all_results))
    parts.append("")

    # 9. Final comparison table
    parts.append(section("Final comparison table"))
    parts.append(build_comparison_table(scores_a, scores_b))
    parts.append("")
    parts.append("Copy this table into answers.txt and write your own explanation there.")

    return "\n".join(parts) + "\n"


def save_report(report_text: str, report_path: Path = DEFAULT_REPORT_PATH) -> Path:
    """Write the report text to a file and return the file path."""
    report_path = Path(report_path)
    report_path.write_text(report_text, encoding="utf-8")
    return report_path
