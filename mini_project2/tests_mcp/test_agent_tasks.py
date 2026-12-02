import os
import sys
import copy
from pathlib import Path
import pytest

# Add the project folder to Python's import path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Dummy key: tests do not make Gemini API calls
os.environ.setdefault("AI_API_KEY", "test-key")

import helpdesk_agent as agent


@pytest.fixture(autouse=True)
def setup_tests(monkeypatch):
    # Keep tests separate from the original ticket database
    monkeypatch.setattr(agent, "tickets", copy.deepcopy(agent.tickets))

    # Avoid writing to the actual trajectory log
    monkeypatch.setattr(agent, "log_event", lambda event, details: None)


# 1. Check an existing open ticket
def test_check_open_ticket():
    result = agent.check_ticket("T-101")
    assert result["status"] == "open"


# 2. Check an existing closed ticket
def test_check_closed_ticket():
    result = agent.check_ticket("T-102")
    assert result["status"] == "closed"


# 3. Check a ticket that does not exist
def test_check_missing_ticket():
    assert agent.check_ticket("T-999") == "Ticket not found"


# 4. Reject an invalid ticket ID
def test_invalid_ticket_id():
    with pytest.raises(Exception):
        agent.check_ticket("ABC")


# 5. Check ticket through the tool executor
def test_execute_check_ticket():
    result = agent.execute_tool(
        "check_ticket", {"ticket_id": "T-101"}
    )
    assert result["status"] == "open"


# 6. Create a ticket with valid details
def test_create_ticket():
    result = agent.create_ticket(
        "Network issue",
        "Unable to connect to office Wi-Fi"
    )
    assert "Ticket created successfully" in result


# 7. Reject a short ticket title
def test_invalid_ticket_title():
    with pytest.raises(Exception):
        agent.create_ticket("Bug", "Application is not working")


# 8. Reject a short ticket description
def test_invalid_ticket_description():
    with pytest.raises(Exception):
        agent.create_ticket("Network issue", "Bad")


# 9. Allow ticket creation after approval
def test_create_ticket_with_approval(monkeypatch):
    monkeypatch.setattr(agent, "get_approval", lambda *args: True)

    result = agent.execute_tool(
        "create_ticket",
        {
            "title": "Network issue",
            "description": "Unable to connect to office Wi-Fi"
        }
    )

    assert "Ticket created successfully" in result


# 10. Cancel ticket creation when approval is denied
def test_create_ticket_without_approval(monkeypatch):
    monkeypatch.setattr(agent, "get_approval", lambda *args: False)

    result = agent.execute_tool(
        "create_ticket",
        {
            "title": "Network issue",
            "description": "Unable to connect to office Wi-Fi"
        }
    )

    assert "approval was denied" in result


# 11. Allow resetting the logged-in user's password
def test_reset_own_password():
    result = agent.reset_password("ayusha")
    assert "Password reset successfully" in result


# 12. Block resetting another user's password
def test_reset_other_user():
    result = agent.reset_password("admin")
    assert "Permission denied" in result


# 13. Reject an invalid username
def test_invalid_username():
    with pytest.raises(Exception):
        agent.reset_password("Ayusha@123")


# 14. Require approval for password reset
def test_reset_password_approval(monkeypatch):
    monkeypatch.setattr(agent, "get_approval", lambda *args: True)

    result = agent.execute_tool(
        "reset_password", {"username": "ayusha"}
    )

    assert "Password reset successfully" in result


# 15. Reject an unknown tool
def test_unknown_tool():
    result = agent.execute_tool("delete_database", {})
    assert result == "Unknown tool"