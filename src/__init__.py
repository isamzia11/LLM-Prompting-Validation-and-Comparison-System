# Name: Isam Zia
# Roll No: TRN-2026-000346
# Date: 2026-12-20

"""
The `src` package holds the main code of the Customer Support LLM Evaluator.

Modules that will live here:
- schemas.py          -> the Pydantic Ticket model
- prompt_manager.py   -> Prompt A and Prompt B templates
- response_parser.py  -> turns a raw LLM reply into a validated Ticket (or an error)
- evaluator.py        -> calculates the scores for both prompts
- report_generator.py -> writes evaluation_report.txt
"""
