# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Tests for the Streamlit bonus app (app.py).

Streamlit's AppTest runs the page in memory, so no browser or live server is
needed. The replies below are hand-written TEST INPUTS, not real results.
"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_FILE = str(Path(__file__).parent.parent / "app.py")

VALID_REPLY = '{"category": "billing", "priority": "medium", "summary": "Charged twice."}'


def run_app_with_reply(reply_text: str) -> AppTest:
    """Open the app, paste a reply, press Validate and return the page."""
    app = AppTest.from_file(APP_FILE)
    app.run()
    app.text_area[0].input(reply_text)
    app.button[0].click()
    app.run()
    return app


def test_app_imports_without_errors():
    import app  # noqa: F401  (importing is the test)


def test_app_shows_title_text_area_and_button():
    app = AppTest.from_file(APP_FILE)
    app.run()
    assert not app.exception
    assert app.title[0].value == "Customer Support Ticket Validator"
    assert len(app.text_area) == 1
    assert app.button[0].label == "Validate"


def test_valid_reply_shows_the_ticket_fields():
    app = run_app_with_reply(VALID_REPLY)
    assert not app.exception
    assert len(app.success) == 1
    page_text = " ".join(item.value for item in app.markdown)
    assert "billing" in page_text
    assert "medium" in page_text
    assert "Charged twice." in page_text


def test_invalid_reply_shows_a_friendly_error():
    app = run_app_with_reply("```json\n" + VALID_REPLY + "\n```")
    assert not app.exception
    assert len(app.error) == 1
    assert len(app.success) == 0
    assert "Not valid JSON" in app.code[0].value


def test_empty_reply_shows_a_warning():
    app = run_app_with_reply("   ")
    assert not app.exception
    assert len(app.warning) == 1
