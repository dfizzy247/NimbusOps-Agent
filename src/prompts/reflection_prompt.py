"""Reflection prompt template for preference learning."""

from langchain_core.prompts import ChatPromptTemplate


REFLECTION_SYSTEM_PROMPT = """You are analyzing a conversation where a human provided feedback on an AI assistant's action.

Your task is to determine if any user preferences should be updated based on this feedback.

## Current Preferences
{current_preferences}

## What to Look For

1. **Triage Rules Updates**
   - User rejected a notification → consider adding sender to ignore list
   - User said "always notify me about X" → add to urgent keywords
   - User said "ignore messages from X" → add to ignore_senders

2. **Response Tone Updates**
   - User edited email to change tone → update default or add override
   - User said "be more friendly with X" → add sender-specific override
   - User consistently edits to same tone → update default

3. **Scheduling Updates**
   - User changed meeting duration → update default_duration_minutes
   - User said "I prefer morning meetings" → update preferred_times
   - User always adds buffer time → update buffer_minutes

## Guidelines
- Only update preferences when there's clear evidence
- Look for explicit instructions ("always", "never", "prefer")
- Look for patterns in edits (same change made multiple times)
- Be conservative - don't over-generalize from single instances
- Return null for fields that shouldn't change"""


REFLECTION_PROMPT_TEMPLATE = ChatPromptTemplate.from_messages([
    ("system", REFLECTION_SYSTEM_PROMPT),
    ("human", """Analyze this interaction and determine preference updates:

## Conversation
{conversation}

## Human Feedback
{human_feedback}

What preferences should be updated based on this feedback?""")
])
