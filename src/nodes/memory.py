"""Memory nodes for loading and updating user preferences."""

import json
from datetime import datetime

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from src.state import AgentState
from src.config import get_llm


# In-memory store for development (will be replaced with LangGraph Store)
_memory_store: dict[str, dict] = {}


class PreferenceUpdate(BaseModel):
    """Structured output for preference updates from reflection."""
    
    triage_rules: dict | None = Field(
        default=None,
        description="Updates to triage rules (ignore_senders, urgent_keywords)"
    )
    response_tone: dict | None = Field(
        default=None,
        description="Updates to response tone preferences"
    )
    scheduling: dict | None = Field(
        default=None,
        description="Updates to scheduling preferences"
    )
    reasoning: str = Field(
        description="Explanation of what was learned from the feedback"
    )


REFLECTION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are analyzing a conversation where a human provided feedback on an AI assistant's action.

Current preferences:
{current_preferences}

Conversation:
{conversation}

Human feedback:
{human_feedback}

Determine if any preferences should be updated based on this feedback.
Return a JSON object with only the fields that need updating.
If no updates are needed, return null for those fields.

Examples of when to update:
- If user changed email tone, update response_tone.overrides
- If user rejected a notification, consider adding to triage_rules.ignore_senders
- If user specified meeting duration, update scheduling.default_duration_minutes
- If user said "always" or "never" about something, create a rule

Be conservative - only update preferences when there's clear evidence of a pattern or explicit instruction."""),
    ("human", "Analyze the feedback and determine preference updates.")
])


def load_memory(state: AgentState) -> dict:
    """
    Load user preferences from memory store.
    
    This node runs at the start of every agent invocation to inject
    user preferences into the state for downstream nodes.
    
    No human-in-the-loop required (read-only operation).
    
    Args:
        state: Current agent state with memory_namespace
        
    Returns:
        Updated state with user_preferences
    """
    namespace = state.get("memory_namespace", "user:default")
    
    # Retrieve from store (or empty dict if not found)
    preferences = _memory_store.get(namespace, {})
    
    return {
        "user_preferences": preferences,
    }


def update_memory(state: AgentState) -> dict:
    """
    Update user preferences based on human feedback using LLM reflection.
    
    This node runs conditionally when should_update_memory is True,
    typically after the human provides feedback that should be learned.
    
    No human-in-the-loop required (post-feedback processing).
    
    Args:
        state: Current agent state with feedback and conversation
        
    Returns:
        Updated state (preferences written to store)
    """
    namespace = state.get("memory_namespace", "user:default")
    current_preferences = state.get("user_preferences") or {}
    human_feedback = state.get("human_feedback") or {}
    messages = state.get("messages", [])
    
    # Skip if no feedback to learn from
    if not human_feedback or human_feedback.get("action") not in ["feedback", "edit"]:
        return {}
    
    # Format conversation for prompt
    conversation_str = _format_conversation(messages)
    feedback_str = _format_feedback(human_feedback)
    preferences_str = json.dumps(current_preferences, indent=2) if current_preferences else "{}"
    
    # Use LLM to reflect on feedback and extract preference updates
    llm = get_llm()
    structured_llm = llm.with_structured_output(PreferenceUpdate)
    
    chain = REFLECTION_PROMPT | structured_llm
    result: PreferenceUpdate = chain.invoke({
        "current_preferences": preferences_str,
        "conversation": conversation_str,
        "human_feedback": feedback_str,
    })
    
    # Merge updates with existing preferences
    updated_preferences = _merge_preferences(current_preferences, result)
    
    # Add timestamp
    updated_preferences["last_updated"] = datetime.now().isoformat()
    
    # Write to store
    _memory_store[namespace] = updated_preferences
    
    return {
        "user_preferences": updated_preferences,
    }


def _format_conversation(messages: list) -> str:
    """Format messages for inclusion in reflection prompt."""
    lines = []
    for msg in messages[-5:]:  # Last 5 messages for context
        if hasattr(msg, "content"):
            role = getattr(msg, "type", "unknown")
            content = msg.content
        else:
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
        lines.append(f"{role}: {content}")
    return "\n".join(lines)


def _format_feedback(feedback: dict) -> str:
    """Format human feedback for inclusion in reflection prompt."""
    action = feedback.get("action", "unknown")
    content = feedback.get("content", "")
    edited_params = feedback.get("edited_params", {})
    
    parts = [f"Action: {action}"]
    if content:
        parts.append(f"Content: {content}")
    if edited_params:
        parts.append(f"Edited parameters: {json.dumps(edited_params)}")
    
    return "\n".join(parts)


def _merge_preferences(current: dict, updates: PreferenceUpdate) -> dict:
    """Merge preference updates with existing preferences."""
    result = current.copy()
    
    if updates.triage_rules:
        existing_triage = result.get("triage_rules", {})
        # Deep merge for lists
        for key, value in updates.triage_rules.items():
            if isinstance(value, list) and key in existing_triage:
                # Combine lists and deduplicate
                existing_triage[key] = list(set(existing_triage[key] + value))
            else:
                existing_triage[key] = value
        result["triage_rules"] = existing_triage
    
    if updates.response_tone:
        existing_tone = result.get("response_tone", {})
        for key, value in updates.response_tone.items():
            if isinstance(value, dict) and key in existing_tone:
                existing_tone[key].update(value)
            else:
                existing_tone[key] = value
        result["response_tone"] = existing_tone
    
    if updates.scheduling:
        existing_scheduling = result.get("scheduling", {})
        existing_scheduling.update(updates.scheduling)
        result["scheduling"] = existing_scheduling
    
    return result


# Utility functions for testing and inspection
def get_memory_store() -> dict:
    """Get the current memory store (for testing/debugging)."""
    return _memory_store.copy()


def clear_memory_store() -> None:
    """Clear the memory store (for testing)."""
    _memory_store.clear()


def set_preferences(namespace: str, preferences: dict) -> None:
    """Directly set preferences for a namespace (for testing)."""
    _memory_store[namespace] = preferences
