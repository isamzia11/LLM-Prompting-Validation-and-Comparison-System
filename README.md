# Customer Support LLM Evaluator — Prompt, Check, and Compare

A small Python project that compares two ways of prompting a chat assistant
to turn customer messages into structured support tickets
(`category`, `priority`, `summary`).

- **Prompt A** is deliberately vague (the baseline).
- **Prompt B** is carefully structured: allowed values, JSON-only output, and
  protection against instructions hidden inside the customer message.

The same five customer messages are sent to a free chat assistant with each
prompt (10 new chats in total). The replies are pasted into the project **by
hand**. The project then validates each reply with Pydantic and compares the
two prompts.

> This project does **not** call any LLM API. It needs no API key, no GPU, and
> no paid account.

> Status: work in progress, built phase by phase. This README will be
> expanded as each phase is finished.

## Requirements

- Python 3.10 or newer (tested with **Python 3.11**)
- Git

## Installation

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows (Command Prompt or PowerShell)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Google Colab

```bash
!git clone <your-repository-url>
%cd <repository-folder>
!pip install -r requirements.txt
```

## Folder structure (planned)

```
data/messages.py            the five test messages and expected categories
prompts/prompts.txt         Prompt A and Prompt B
src/                        schemas, prompt manager, parser, evaluator, report
tests/                      pytest tests
replies.py                  the 10 real replies, pasted by hand
check.py                    runs the full evaluation
answers.txt                 comparison table + your own explanation
.github/workflows/          GitHub Actions (CI)
```

## Continuous integration

Every push and pull request runs `.github/workflows/ci.yml` on GitHub. It
installs the dependencies and checks that the project imports correctly.
