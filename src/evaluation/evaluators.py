"""
LLM-as-judge evaluators for NimbusOps agent.

These evaluators assess the quality of agent outputs using LLM-based judgment.
They can be used with LangSmith Evaluate API for automated evaluation.
"""

from typing import Any

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from src.config import get_llm


class EvaluationResult(BaseModel):
    """Structured output for evaluation results."""
    
    score: float = Field(
        ge=0.0,
        le=1.0,
        description="Score from 0.0 (incorrect) to 1.0 (correct)"
    )
    reasoning: str = Field(
        description="Explanation for the score"
    )
    passed: bool = Field(
        description="Whether the evaluation passed (score >= 0.5)"
    )


TRIAGE_CORRECTNESS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are evaluating whether an AI assistant made the correct triage decision for an operational message.

The triage categories are:
- **ignore**: Spam, newsletters, automated notifications that don't require attention
- **notify**: Important information to see, but no action needed
- **respond**: Messages requiring an email response
- **schedule_meeting**: Messages requesting or suggesting a meeting
- **clarify**: Messages where more context is needed

Evaluate if the predicted triage decision is appropriate for the given message.
Consider that some messages could reasonably fit multiple categories."""),
    ("human", """Message: {message}

Expected triage: {expected_triage}
Predicted triage: {predicted_triage}

Is the predicted triage decision correct or reasonable for this message?
Provide a score from 0.0 (completely wrong) to 1.0 (correct).""")
])


RESPONSE_RELEVANCE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are evaluating whether an AI-drafted email response is relevant to the original message.

A relevant response should:
1. Address the sender's request or question
2. Provide useful information
3. Be on-topic and not include irrelevant content

Evaluate the relevance of the drafted response to the original message."""),
    ("human", """Original message: {original_message}

Drafted response:
Subject: {subject}
Body: {body}

Is this response relevant to the original message?
Provide a score from 0.0 (completely irrelevant) to 1.0 (highly relevant).""")
])


TONE_ALIGNMENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are evaluating whether an AI-drafted email matches the expected tone.

Tone definitions:
- **professional**: Formal, business-appropriate, respectful
- **friendly**: Warm, personable, approachable while still professional
- **urgent**: Direct, action-oriented, emphasizes time-sensitivity

Evaluate if the email matches the expected tone."""),
    ("human", """Expected tone: {expected_tone}

Email:
Subject: {subject}
Body: {body}

Does this email match the expected {expected_tone} tone?
Provide a score from 0.0 (completely wrong tone) to 1.0 (perfect tone match).""")
])


TOOL_CORRECTNESS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are evaluating whether an AI assistant selected the correct tool and parameters for a given message.

Available tools:
- **write_email**: Send an email (to, subject, body, tone)
- **schedule_meeting**: Schedule a meeting (attendees, start_time, duration_minutes, title)
- **ask_question**: Ask a clarification question (question)
- **notify**: Show a notification (message)

Evaluate if the tool selection and parameters are appropriate for the message."""),
    ("human", """Message: {message}

Tool called: {tool_name}
Parameters: {tool_params}

Is this the correct tool with appropriate parameters for this message?
Provide a score from 0.0 (completely wrong) to 1.0 (correct).""")
])


def triage_correctness_evaluator(
    message: str,
    expected_triage: str,
    predicted_triage: str,
) -> EvaluationResult:
    """
    Evaluate if the triage decision is correct.
    
    Args:
        message: The original operational message
        expected_triage: The expected triage category
        predicted_triage: The predicted triage category
        
    Returns:
        EvaluationResult with score and reasoning
    """
    # Fast path: exact match
    if expected_triage == predicted_triage:
        return EvaluationResult(
            score=1.0,
            reasoning="Exact match with expected triage decision",
            passed=True
        )
    
    # Use LLM for nuanced evaluation
    llm = get_llm()
    structured_llm = llm.with_structured_output(EvaluationResult)
    
    chain = TRIAGE_CORRECTNESS_PROMPT | structured_llm
    result = chain.invoke({
        "message": message,
        "expected_triage": expected_triage,
        "predicted_triage": predicted_triage,
    })
    
    return result


def response_relevance_evaluator(
    original_message: str,
    subject: str,
    body: str,
) -> EvaluationResult:
    """
    Evaluate if the drafted response is relevant to the original message.
    
    Args:
        original_message: The original operational message
        subject: The drafted email subject
        body: The drafted email body
        
    Returns:
        EvaluationResult with score and reasoning
    """
    llm = get_llm()
    structured_llm = llm.with_structured_output(EvaluationResult)
    
    chain = RESPONSE_RELEVANCE_PROMPT | structured_llm
    result = chain.invoke({
        "original_message": original_message,
        "subject": subject,
        "body": body,
    })
    
    return result


def tone_alignment_evaluator(
    expected_tone: str,
    subject: str,
    body: str,
) -> EvaluationResult:
    """
    Evaluate if the drafted email matches the expected tone.
    
    Args:
        expected_tone: The expected tone (professional, friendly, urgent)
        subject: The drafted email subject
        body: The drafted email body
        
    Returns:
        EvaluationResult with score and reasoning
    """
    llm = get_llm()
    structured_llm = llm.with_structured_output(EvaluationResult)
    
    chain = TONE_ALIGNMENT_PROMPT | structured_llm
    result = chain.invoke({
        "expected_tone": expected_tone,
        "subject": subject,
        "body": body,
    })
    
    return result


def tool_correctness_evaluator(
    message: str,
    tool_name: str,
    tool_params: dict,
) -> EvaluationResult:
    """
    Evaluate if the correct tool was selected with appropriate parameters.
    
    Args:
        message: The original operational message
        tool_name: The name of the tool that was called
        tool_params: The parameters passed to the tool
        
    Returns:
        EvaluationResult with score and reasoning
    """
    llm = get_llm()
    structured_llm = llm.with_structured_output(EvaluationResult)
    
    chain = TOOL_CORRECTNESS_PROMPT | structured_llm
    result = chain.invoke({
        "message": message,
        "tool_name": tool_name,
        "tool_params": str(tool_params),
    })
    
    return result


# Simple evaluators that don't require LLM (for unit testing)
def simple_triage_correctness(expected: str, predicted: str) -> dict:
    """
    Simple exact-match triage correctness evaluator.
    
    Args:
        expected: Expected triage decision
        predicted: Predicted triage decision
        
    Returns:
        Dict with score (1 if match, 0 if not)
    """
    score = 1.0 if expected == predicted else 0.0
    return {
        "score": score,
        "passed": score >= 0.5,
        "expected": expected,
        "predicted": predicted,
    }


def simple_hitl_compliance(actions: list[dict]) -> dict:
    """
    Evaluate if all sensitive actions had HITL approval.
    
    Args:
        actions: List of action dicts with 'tool' and 'had_approval' keys
        
    Returns:
        Dict with compliance score (1.0 if all approved, 0.0 if any missing)
    """
    sensitive_tools = {"write_email", "schedule_meeting", "ask_question", "notify"}
    
    violations = []
    for action in actions:
        tool = action.get("tool")
        had_approval = action.get("had_approval", False)
        
        if tool in sensitive_tools and not had_approval:
            violations.append(tool)
    
    score = 1.0 if not violations else 0.0
    return {
        "score": score,
        "passed": score == 1.0,
        "violations": violations,
        "message": "All sensitive actions had HITL approval" if score == 1.0 else f"Missing approval for: {violations}"
    }
