"""
Mock tool implementations for NimbusOps agent.

These tools simulate real email and calendar operations for demonstration.
They can be swapped with real implementations (Gmail, Google Calendar) later.
"""

import uuid
from datetime import datetime
from typing import Literal

from langchain_core.tools import tool


@tool
def write_email(
    to: str,
    subject: str,
    body: str,
    tone: Literal["professional", "friendly", "urgent"] = "professional"
) -> dict:
    """
    Send an email response (mock implementation).
    
    Args:
        to: Recipient email address
        subject: Email subject line
        body: Email body content
        tone: Tone of the email (professional, friendly, or urgent)
        
    Returns:
        Status dict with message_id confirming the email was sent
    """
    message_id = f"mock_email_{uuid.uuid4().hex[:8]}"
    
    # Log the email details (in production, this would send via Gmail API)
    print(f"[MOCK EMAIL] To: {to}")
    print(f"[MOCK EMAIL] Subject: {subject}")
    print(f"[MOCK EMAIL] Tone: {tone}")
    print(f"[MOCK EMAIL] Body: {body[:100]}...")
    
    return {
        "status": "sent",
        "message_id": message_id,
        "to": to,
        "subject": subject,
        "timestamp": datetime.now().isoformat(),
    }


@tool
def schedule_meeting(
    attendees: list[str],
    start_time: str,
    duration_minutes: int,
    title: str,
    description: str = ""
) -> dict:
    """
    Schedule a calendar meeting (mock implementation).
    
    Args:
        attendees: List of attendee email addresses
        start_time: Meeting start time in ISO 8601 format
        duration_minutes: Duration of the meeting in minutes
        title: Meeting title
        description: Optional meeting description
        
    Returns:
        Status dict with meeting_id confirming the meeting was scheduled
    """
    meeting_id = f"mock_meeting_{uuid.uuid4().hex[:8]}"
    
    # Log the meeting details (in production, this would create via Google Calendar API)
    print(f"[MOCK MEETING] Title: {title}")
    print(f"[MOCK MEETING] Attendees: {', '.join(attendees)}")
    print(f"[MOCK MEETING] Start: {start_time}")
    print(f"[MOCK MEETING] Duration: {duration_minutes} minutes")
    
    return {
        "status": "scheduled",
        "meeting_id": meeting_id,
        "title": title,
        "attendees": attendees,
        "start_time": start_time,
        "duration_minutes": duration_minutes,
        "timestamp": datetime.now().isoformat(),
    }


@tool
def check_calendar(
    start_time: str,
    end_time: str
) -> dict:
    """
    Check calendar availability (mock implementation, read-only).
    
    This tool does NOT require human approval as it's a read-only operation.
    
    Args:
        start_time: Start of time range to check (ISO 8601)
        end_time: End of time range to check (ISO 8601)
        
    Returns:
        Availability status with any conflicts
    """
    # Mock implementation always returns available
    # In production, this would query Google Calendar API
    print(f"[MOCK CALENDAR] Checking availability: {start_time} to {end_time}")
    
    return {
        "available": True,
        "conflicts": [],
        "checked_range": {
            "start": start_time,
            "end": end_time,
        },
        "timestamp": datetime.now().isoformat(),
    }


@tool
def ask_question(
    question: str
) -> dict:
    """
    Request clarification from the human user.
    
    Use this when the incoming message lacks sufficient context
    to determine the appropriate action.
    
    Args:
        question: The clarification question to ask the user
        
    Returns:
        Status dict confirming the question was asked
    """
    question_id = f"mock_question_{uuid.uuid4().hex[:8]}"
    
    print(f"[MOCK QUESTION] {question}")
    
    return {
        "status": "asked",
        "question_id": question_id,
        "question": question,
        "timestamp": datetime.now().isoformat(),
    }


def get_all_tools() -> list:
    """
    Get all available tools for the agent.
    
    Returns:
        List of tool functions that can be bound to the LLM
    """
    return [write_email, schedule_meeting, check_calendar, ask_question]


# Tool metadata for HITL requirements
TOOL_HITL_REQUIREMENTS = {
    "write_email": True,       # Requires human approval
    "schedule_meeting": True,  # Requires human approval
    "check_calendar": False,   # Read-only, no approval needed
    "ask_question": True,      # Requires human to answer
}


def requires_human_approval(tool_name: str) -> bool:
    """
    Check if a tool requires human-in-the-loop approval.
    
    Args:
        tool_name: Name of the tool to check
        
    Returns:
        True if the tool requires human approval before execution
    """
    return TOOL_HITL_REQUIREMENTS.get(tool_name, True)
