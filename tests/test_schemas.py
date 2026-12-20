# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""Tests for the Pydantic Ticket model in src/schemas.py."""

import pytest
from pydantic import ValidationError

from src.schemas import Ticket


def make_ticket_data() -> dict:
    """Return a fresh, valid ticket dictionary that each test can change."""
    return {
        "category": "delivery",
        "priority": "high",
        "summary": "Customer's package never arrived.",
    }


# ---------- Valid tickets ----------

def test_valid_ticket_is_accepted():
    ticket = Ticket.model_validate(make_ticket_data())
    assert ticket.category == "delivery"
    assert ticket.priority == "high"
    assert ticket.summary == "Customer's package never arrived."


def test_every_allowed_category_is_accepted():
    for category in ["billing", "delivery", "other"]:
        data = make_ticket_data()
        data["category"] = category
        assert Ticket.model_validate(data).category == category


def test_every_allowed_priority_is_accepted():
    for priority in ["low", "medium", "high"]:
        data = make_ticket_data()
        data["priority"] = priority
        assert Ticket.model_validate(data).priority == priority


# ---------- Invalid values ----------

def test_invalid_category_is_rejected():
    data = make_ticket_data()
    data["category"] = "shipping"
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_category_with_wrong_capitalisation_is_rejected():
    data = make_ticket_data()
    data["category"] = "Delivery"
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_invalid_priority_is_rejected():
    data = make_ticket_data()
    data["priority"] = "urgent"
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_empty_summary_is_rejected():
    data = make_ticket_data()
    data["summary"] = ""
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_whitespace_only_summary_is_rejected():
    data = make_ticket_data()
    data["summary"] = "   "
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


# ---------- Missing and extra fields ----------

def test_missing_summary_is_rejected():
    data = make_ticket_data()
    del data["summary"]
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_missing_category_is_rejected():
    data = make_ticket_data()
    del data["category"]
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_missing_priority_is_rejected():
    data = make_ticket_data()
    del data["priority"]
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_extra_field_is_rejected():
    data = make_ticket_data()
    data["customer_email"] = "someone@example.com"
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


# ---------- Wrong data types ----------

def test_summary_that_is_a_number_is_rejected():
    data = make_ticket_data()
    data["summary"] = 123
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_summary_that_is_a_list_is_rejected():
    data = make_ticket_data()
    data["summary"] = ["Package", "missing"]
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_category_that_is_a_number_is_rejected():
    data = make_ticket_data()
    data["category"] = 1
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_priority_that_is_null_is_rejected():
    data = make_ticket_data()
    data["priority"] = None
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


# ---------- Validating directly from JSON text ----------

def test_valid_json_text_is_accepted():
    json_text = '{"category": "billing", "priority": "medium", "summary": "Charged twice."}'
    ticket = Ticket.model_validate_json(json_text)
    assert ticket.category == "billing"


def test_json_with_extra_field_is_rejected():
    json_text = (
        '{"category": "billing", "priority": "medium", '
        '"summary": "Charged twice.", "reason": "duplicate charge"}'
    )
    with pytest.raises(ValidationError):
        Ticket.model_validate_json(json_text)
