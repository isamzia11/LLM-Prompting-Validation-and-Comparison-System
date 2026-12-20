# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
The Ticket model: the exact shape a valid support ticket must have.

A reply from the chat assistant is only "valid format" if it matches this
model. Pydantic does the checking for us and explains what is wrong.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Ticket(BaseModel):
    """A customer support ticket with exactly three fields."""

    # extra="forbid" -> any field other than the three below is an error.
    #                   The assignment asks for exactly three fields.
    # strict=True    -> no automatic type conversion. For example, the number
    #                   5 is NOT turned into the text "5"; it is rejected.
    model_config = ConfigDict(extra="forbid", strict=True)

    # category: Literal means only these exact strings are allowed.
    # "Billing" (capital B) or "shipping" would be rejected.
    category: Literal["billing", "delivery", "other"] = Field(
        description="The type of problem: billing, delivery or other."
    )

    # priority: again, only these three exact strings are allowed.
    priority: Literal["low", "medium", "high"] = Field(
        description="How urgent the ticket is: low, medium or high."
    )

    # summary: must be text, at least one character long, and contain at
    # least one non-space character (pattern \S), so "" and "   " are rejected.
    summary: str = Field(
        min_length=1,
        pattern=r"\S",
        description="A short, non-empty description of the customer's request.",
    )
