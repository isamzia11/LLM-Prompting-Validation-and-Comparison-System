# Name: <Your Name>
# Roll No: <Your Roll Number>
# Date: <Date>

"""
Bonus: a small web page to check one chat-assistant reply.

Run it with:
    streamlit run app.py

Paste a reply, press Validate, and see the category, priority and summary,
or a friendly error. It uses the SAME parser and Ticket schema as check.py,
never calls an LLM, and never repairs a reply.
"""

import streamlit as st

from src.response_parser import parse_response


def show_valid_ticket(ticket) -> None:
    """Show the three fields of a valid ticket."""
    st.success("Valid ticket! This reply passes the Ticket schema.")
    st.write(f"**Category:** {ticket.category}")
    st.write(f"**Priority:** {ticket.priority}")
    st.write(f"**Summary:** {ticket.summary}")


def show_invalid_reply(error_message: str) -> None:
    """Show a friendly message explaining why the reply is not valid."""
    st.error(
        "This reply is not a valid ticket. It must be ONLY a JSON object with "
        "the fields category, priority and summary: no extra text and no code fences."
    )
    st.write("**What is wrong:**")
    st.code(error_message, language="text")


def main() -> None:
    st.title("Customer Support Ticket Validator")
    st.write(
        "Paste one reply from the chat assistant below and press **Validate**. "
        "The reply is checked exactly as pasted; nothing is fixed automatically."
    )

    reply_text = st.text_area("LLM reply", height=200, placeholder='{"category": ...}')

    if st.button("Validate"):
        if reply_text.strip() == "":
            st.warning("Please paste a reply first.")
            return

        result = parse_response(reply_text)
        if result["is_valid"]:
            show_valid_ticket(result["ticket"])
        else:
            show_invalid_reply(result["error"])


# `streamlit run app.py` runs this file as "__main__", so the page appears.
# A plain `import app` (used by the tests and CI) does not draw anything.
if __name__ == "__main__":
    main()
