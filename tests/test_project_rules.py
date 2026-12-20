# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""Checks for the project-wide rules from the assignment brief."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent

# Folders that are not part of our own code.
SKIPPED_FOLDERS = [".venv", "venv", "env", ".git", "__pycache__", ".pytest_cache"]


def find_project_python_files() -> list[Path]:
    """Return every .py file that belongs to the project."""
    python_files = []
    for path in PROJECT_ROOT.rglob("*.py"):
        relative_parts = path.relative_to(PROJECT_ROOT).parts
        is_skipped = False
        for part in relative_parts:
            if part in SKIPPED_FOLDERS:
                is_skipped = True
        if not is_skipped:
            python_files.append(path)
    return python_files


def test_project_has_python_files():
    assert len(find_project_python_files()) > 0


def test_every_python_file_starts_with_the_student_header():
    for path in find_project_python_files():
        first_lines = path.read_text(encoding="utf-8").splitlines()[:3]
        assert len(first_lines) == 3, f"{path.name} is too short to have the header"
        assert first_lines[0].startswith("# Name:"), f"{path.name}: line 1 must be '# Name:'"
        assert first_lines[1].startswith("# Roll No:"), f"{path.name}: line 2 must be '# Roll No:'"
        assert first_lines[2].startswith("# Date:"), f"{path.name}: line 3 must be '# Date:'"


def test_requirements_contain_the_three_dependencies():
    requirements = (PROJECT_ROOT / "requirements.txt").read_text(encoding="utf-8")
    for package in ["pydantic", "pytest", "streamlit"]:
        assert package in requirements
