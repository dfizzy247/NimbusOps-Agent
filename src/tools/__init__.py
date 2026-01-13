"""Tool definitions for NimbusOps agent."""

from src.tools.mock_tools import (
    write_email,
    schedule_meeting,
    check_calendar,
    ask_question,
    get_all_tools,
)

__all__ = [
    "write_email",
    "schedule_meeting", 
    "check_calendar",
    "ask_question",
    "get_all_tools",
]
