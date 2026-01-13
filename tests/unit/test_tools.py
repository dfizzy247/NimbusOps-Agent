"""Unit tests for mock tools."""

import pytest
from src.tools.mock_tools import (
    write_email,
    schedule_meeting,
    check_calendar,
    ask_question,
    get_all_tools,
    requires_human_approval,
)


class TestWriteEmail:
    """Tests for write_email tool."""
    
    def test_write_email_returns_success(self):
        """Verify email tool returns success status."""
        result = write_email.invoke({
            "to": "test@example.com",
            "subject": "Test Subject",
            "body": "Test body content",
            "tone": "professional",
        })
        
        assert result["status"] == "sent"
        assert "message_id" in result
        assert result["to"] == "test@example.com"
        assert result["subject"] == "Test Subject"
    
    def test_write_email_default_tone(self):
        """Verify email tool uses default professional tone."""
        result = write_email.invoke({
            "to": "test@example.com",
            "subject": "Test",
            "body": "Test body",
        })
        
        assert result["status"] == "sent"


class TestScheduleMeeting:
    """Tests for schedule_meeting tool."""
    
    def test_schedule_meeting_returns_success(self):
        """Verify meeting tool returns success status."""
        result = schedule_meeting.invoke({
            "attendees": ["user1@example.com", "user2@example.com"],
            "start_time": "2026-01-15T14:00:00Z",
            "duration_minutes": 30,
            "title": "Test Meeting",
            "description": "Test description",
        })
        
        assert result["status"] == "scheduled"
        assert "meeting_id" in result
        assert result["title"] == "Test Meeting"
        assert result["duration_minutes"] == 30
    
    def test_schedule_meeting_with_attendees(self):
        """Verify meeting includes all attendees."""
        attendees = ["a@test.com", "b@test.com", "c@test.com"]
        result = schedule_meeting.invoke({
            "attendees": attendees,
            "start_time": "2026-01-15T14:00:00Z",
            "duration_minutes": 60,
            "title": "Team Sync",
        })
        
        assert result["attendees"] == attendees


class TestCheckCalendar:
    """Tests for check_calendar tool."""
    
    def test_check_calendar_returns_availability(self):
        """Verify calendar check returns availability."""
        result = check_calendar.invoke({
            "start_time": "2026-01-15T14:00:00Z",
            "end_time": "2026-01-15T15:00:00Z",
        })
        
        assert result["available"] == True
        assert "conflicts" in result
        assert result["conflicts"] == []
    
    def test_check_calendar_includes_time_range(self):
        """Verify calendar check includes checked range."""
        result = check_calendar.invoke({
            "start_time": "2026-01-15T09:00:00Z",
            "end_time": "2026-01-15T17:00:00Z",
        })
        
        assert result["checked_range"]["start"] == "2026-01-15T09:00:00Z"
        assert result["checked_range"]["end"] == "2026-01-15T17:00:00Z"


class TestAskQuestion:
    """Tests for ask_question tool."""
    
    def test_ask_question_returns_success(self):
        """Verify question tool returns success status."""
        result = ask_question.invoke({
            "question": "What is the priority of this task?",
        })
        
        assert result["status"] == "asked"
        assert "question_id" in result
        assert result["question"] == "What is the priority of this task?"


class TestToolRegistry:
    """Tests for tool registry functions."""
    
    def test_get_all_tools_returns_four_tools(self):
        """Verify all 4 tools are returned."""
        tools = get_all_tools()
        
        assert len(tools) == 4
        tool_names = [t.name for t in tools]
        assert "write_email" in tool_names
        assert "schedule_meeting" in tool_names
        assert "check_calendar" in tool_names
        assert "ask_question" in tool_names
    
    def test_hitl_requirements(self):
        """Verify HITL requirements are correctly set."""
        assert requires_human_approval("write_email") == True
        assert requires_human_approval("schedule_meeting") == True
        assert requires_human_approval("check_calendar") == False
        assert requires_human_approval("ask_question") == True
    
    def test_unknown_tool_requires_approval(self):
        """Verify unknown tools default to requiring approval."""
        assert requires_human_approval("unknown_tool") == True
