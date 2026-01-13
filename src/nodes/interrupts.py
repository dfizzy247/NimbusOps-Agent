"""Interrupt nodes for human-in-the-loop approval."""

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from src.state import AgentState
from src.config import get_llm


class EmailDraft(BaseModel):
    """Structured output for email drafting."""
    
    to: str = Field(description="Recipient email address")
    subject: str = Field(description="Email subject line")
    body: str = Field(description="Email body content")
    tone: str = Field(description="Tone used in the email")


class MeetingProposal(BaseModel):
    """Structured output for meeting scheduling."""
    
    title: str = Field(description="Meeting title")
    attendees: list[str] = Field(description="List of attendee emails")
    proposed_time: str = Field(description="Proposed meeting time (ISO 8601)")
    duration_minutes: int = Field(description="Meeting duration in minutes")
    description: str = Field(description="Meeting description/agenda")


EMAIL_DRAFT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are drafting an email response to an operational message.

User's preferred tone: {tone}
Additional preferences: {preferences}

Draft a clear, concise email response that:
1. Addresses the sender's request or question
2. Matches the specified tone
3. Is professional and actionable

Extract the recipient email from the original message if possible, 
otherwise use a placeholder like "sender@example.com"."""),
    ("human", "{message}")
])


MEETING_PROPOSAL_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are proposing a meeting based on an operational message.

User's scheduling preferences:
- Default duration: {default_duration} minutes
- Preferred times: {preferred_times}

Based on the message, propose a meeting with:
1. A clear, descriptive title
2. Relevant attendees (extract from message or use placeholders)
3. A reasonable time (use ISO 8601 format, suggest tomorrow if no time specified)
4. Appropriate duration based on the topic
5. A brief agenda/description

Extract attendee emails from the original message if possible."""),
    ("human", "{message}")
])


def notify_interrupt(state: AgentState) -> dict:
    """
    Prepare notification and trigger HITL interrupt.
    
    This node formats the important message as a notification
    and sets up the pending action for human review.
    
    HITL REQUIRED: Human must acknowledge the notification.
    
    Args:
        state: Current agent state with messages
        
    Returns:
        Updated state with pending_tool_call for notification
    """
    messages = state.get("messages", [])
    if not messages:
        return {"pending_tool_call": None}
    
    latest_message = messages[-1]
    message_content = (
        latest_message.content 
        if hasattr(latest_message, "content") 
        else str(latest_message.get("content", ""))
    )
    
    # Format notification
    notification = f"📢 Important: {message_content[:200]}..."
    
    return {
        "pending_tool_call": {
            "tool": "notify",
            "tool_args": {
                "message": notification,
                "original_content": message_content,
            }
        }
    }


def draft_response(state: AgentState) -> dict:
    """
    Generate email response using LLM and trigger HITL interrupt.
    
    This node drafts an email based on the incoming message and
    user preferences, then pauses for human approval.
    
    HITL REQUIRED: Human must approve/edit email before sending.
    
    Args:
        state: Current agent state with messages and preferences
        
    Returns:
        Updated state with pending_tool_call containing email draft
    """
    messages = state.get("messages", [])
    preferences = state.get("user_preferences") or {}
    
    if not messages:
        return {"pending_tool_call": None}
    
    latest_message = messages[-1]
    message_content = (
        latest_message.content 
        if hasattr(latest_message, "content") 
        else str(latest_message.get("content", ""))
    )
    
    # Get tone preference
    response_tone = preferences.get("response_tone", {})
    tone = response_tone.get("default", "professional")
    
    # Format additional preferences
    preferences_str = _format_email_preferences(preferences)
    
    # Generate email draft using LLM
    from src.nodes.interrupts_helpers import get_structured_output
    llm = get_llm()
    
    draft: EmailDraft = get_structured_output(
        llm=llm,
        prompt=EMAIL_DRAFT_PROMPT,
        schema=EmailDraft,
        input_vars={
            "message": message_content,
            "tone": tone,
            "preferences": preferences_str,
        }
    )
    
    return {
        "pending_tool_call": {
            "tool": "write_email",
            "tool_args": {
                "to": draft.to,
                "subject": draft.subject,
                "body": draft.body,
                "tone": draft.tone,
            }
        }
    }


def schedule_interrupt(state: AgentState) -> dict:
    """
    Prepare meeting details and trigger HITL interrupt.
    
    This node proposes a meeting based on the incoming message
    and user preferences, then pauses for human approval.
    
    HITL REQUIRED: Human must approve/edit meeting before scheduling.
    
    Args:
        state: Current agent state with messages and preferences
        
    Returns:
        Updated state with pending_tool_call containing meeting proposal
    """
    messages = state.get("messages", [])
    preferences = state.get("user_preferences") or {}
    
    if not messages:
        return {"pending_tool_call": None}
    
    latest_message = messages[-1]
    message_content = (
        latest_message.content 
        if hasattr(latest_message, "content") 
        else str(latest_message.get("content", ""))
    )
    
    # Get scheduling preferences
    scheduling = preferences.get("scheduling", {})
    default_duration = scheduling.get("default_duration_minutes", 30)
    preferred_times = scheduling.get("preferred_times", ["14:00-17:00"])
    
    # Generate meeting proposal using LLM
    from src.nodes.interrupts_helpers import get_structured_output
    llm = get_llm()
    
    proposal: MeetingProposal = get_structured_output(
        llm=llm,
        prompt=MEETING_PROPOSAL_PROMPT,
        schema=MeetingProposal,
        input_vars={
            "message": message_content,
            "default_duration": default_duration,
            "preferred_times": ", ".join(preferred_times),
        }
    )
    
    return {
        "pending_tool_call": {
            "tool": "schedule_meeting",
            "tool_args": {
                "attendees": proposal.attendees,
                "start_time": proposal.proposed_time,
                "duration_minutes": proposal.duration_minutes,
                "title": proposal.title,
                "description": proposal.description,
            }
        }
    }


def clarify_interrupt(state: AgentState) -> dict:
    """
    Prepare clarification question and trigger HITL interrupt.
    
    This node surfaces the clarification question generated by
    the triage node for the human to answer.
    
    HITL REQUIRED: Human must provide the requested information.
    
    Args:
        state: Current agent state with clarification_question
        
    Returns:
        Updated state with pending_tool_call containing question
    """
    question = state.get("clarification_question")
    
    if not question:
        question = "Could you provide more context about this message?"
    
    return {
        "pending_tool_call": {
            "tool": "ask_question",
            "tool_args": {
                "question": question,
            }
        }
    }


def _format_email_preferences(preferences: dict) -> str:
    """Format preferences for email drafting prompt."""
    lines = []
    
    response_tone = preferences.get("response_tone", {})
    if overrides := response_tone.get("overrides"):
        for sender, tone in overrides.items():
            lines.append(f"- Use {tone} tone for messages from {sender}")
    
    return "\n".join(lines) if lines else "No additional preferences."
