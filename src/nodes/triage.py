"""Triage node for classifying incoming messages."""

from typing import Literal

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from src.state import AgentState
from src.config import get_llm


class TriageDecision(BaseModel):
    """Structured output for triage classification."""
    
    decision: Literal["ignore", "notify", "respond", "schedule_meeting", "clarify"] = Field(
        description="The triage decision for the incoming message"
    )
    reasoning: str = Field(
        description="Brief explanation for the triage decision"
    )
    clarification_question: str | None = Field(
        default=None,
        description="If decision is 'clarify', the question to ask the user"
    )


TRIAGE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an AI operations assistant that triages incoming operational messages.

Your task is to classify each message into one of these categories:
- **ignore**: Spam, newsletters, automated notifications that don't require attention
- **notify**: Important information the user should see, but no action needed (e.g., FYI messages, status updates)
- **respond**: Messages that require an email response (e.g., questions, requests for information)
- **schedule_meeting**: Messages requesting or suggesting a meeting
- **clarify**: Messages where you need more context to determine the appropriate action

User Preferences:
{user_preferences}

Consider the user's preferences when making your decision. For example:
- If certain senders are in the ignore list, ignore their messages
- If certain keywords indicate urgency, prioritize accordingly
- Match the user's preferred response tone when applicable

Be decisive and consistent in your classifications."""),
    ("human", "{message}")
])


def triage_message(state: AgentState) -> dict:
    """
    Classify incoming message into triage categories.
    
    This node uses structured output to ensure consistent classification.
    No human-in-the-loop required as this is a read-only decision.
    
    Args:
        state: Current agent state with messages and preferences
        
    Returns:
        Updated state with triage_decision and optional clarification_question
    """
    # Get the latest user message - check early to avoid LLM initialization
    messages = state.get("messages", [])
    if not messages:
        return {
            "triage_decision": "ignore",
            "clarification_question": None,
        }
    
    llm = get_llm()
    
    latest_message = messages[-1]
    message_content = (
        latest_message.content 
        if hasattr(latest_message, "content") 
        else str(latest_message.get("content", ""))
    )
    
    # Format user preferences for prompt
    preferences = state.get("user_preferences") or {}
    preferences_str = _format_preferences(preferences)
    
    # Check if LLM supports structured output (OpenAI does, HuggingFace doesn't)
    try:
        structured_llm = llm.with_structured_output(TriageDecision)
        chain = TRIAGE_PROMPT | structured_llm
        result: TriageDecision = chain.invoke({
            "message": message_content,
            "user_preferences": preferences_str,
        })
    except NotImplementedError:
        # Fallback for HuggingFace: use JSON parsing from text output
        import json
        from langchain_core.output_parsers import JsonOutputParser
        
        # Enhanced prompt for JSON output
        json_prompt = TRIAGE_PROMPT.partial(
            format_instructions="""
You must respond with valid JSON in this exact format:
{
  "decision": "ignore|notify|respond|schedule_meeting|clarify",
  "reasoning": "brief explanation",
  "clarification_question": "question text or null"
}"""
        )
        
        chain = json_prompt | llm
        response = chain.invoke({
            "message": message_content,
            "user_preferences": preferences_str,
        })
        
        # Parse JSON from response
        response_text = response.content if hasattr(response, 'content') else str(response)
        
        # Extract JSON from response (handle markdown code blocks)
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        try:
            parsed = json.loads(response_text)
            result = TriageDecision(**parsed)
        except (json.JSONDecodeError, Exception) as e:
            # Fallback to simple keyword matching if JSON parsing fails
            response_lower = response_text.lower()
            if "schedule" in response_lower or "meeting" in response_lower:
                decision = "schedule_meeting"
            elif "respond" in response_lower or "reply" in response_lower:
                decision = "respond"
            elif "clarify" in response_lower or "question" in response_lower:
                decision = "clarify"
            elif "ignore" in response_lower:
                decision = "ignore"
            else:
                decision = "notify"
            
            result = TriageDecision(
                decision=decision,
                reasoning=f"Parsed from response: {response_text[:100]}",
                clarification_question=None
            )
    
    return {
        "triage_decision": result.decision,
        "clarification_question": result.clarification_question,
    }


def _format_preferences(preferences: dict) -> str:
    """Format user preferences for inclusion in prompt."""
    if not preferences:
        return "No preferences set yet."
    
    lines = []
    
    # Triage rules
    triage_rules = preferences.get("triage_rules", {})
    if triage_rules:
        if ignore_senders := triage_rules.get("ignore_senders"):
            lines.append(f"- Ignore messages from: {', '.join(ignore_senders)}")
        if urgent_keywords := triage_rules.get("urgent_keywords"):
            lines.append(f"- Treat as urgent if contains: {', '.join(urgent_keywords)}")
    
    # Response tone
    response_tone = preferences.get("response_tone", {})
    if response_tone:
        if default_tone := response_tone.get("default"):
            lines.append(f"- Default email tone: {default_tone}")
        if overrides := response_tone.get("overrides"):
            for sender, tone in overrides.items():
                lines.append(f"- Use {tone} tone for {sender}")
    
    # Scheduling
    scheduling = preferences.get("scheduling", {})
    if scheduling:
        if duration := scheduling.get("default_duration_minutes"):
            lines.append(f"- Default meeting duration: {duration} minutes")
        if times := scheduling.get("preferred_times"):
            lines.append(f"- Preferred meeting times: {', '.join(times)}")
    
    return "\n".join(lines) if lines else "No preferences set yet."
