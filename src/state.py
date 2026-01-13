"""Agent state schema for NimbusOps."""

from typing import Annotated, Literal
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """
    Core state for the NimbusOps agent.
    
    This state flows through all nodes in the graph and maintains
    the complete context for processing operational messages.
    """
    
    # Message history (user input + agent responses)
    # Uses add_messages reducer for proper message handling
    messages: Annotated[list, add_messages]
    
    # Triage decision from classification node
    # Determines routing to appropriate action node
    triage_decision: Literal["ignore", "notify", "respond", "schedule_meeting", "clarify"] | None
    
    # Clarification question if context is insufficient
    clarification_question: str | None
    
    # Tool calls pending human approval
    # Format: {tool_name: str, tool_args: dict}
    pending_tool_call: dict | None
    
    # Human feedback from interrupt
    # Format: {action: "accept"|"edit"|"feedback"|"ignore", content: str, edited_params: dict}
    human_feedback: dict | None
    
    # Memory namespace for this user/team (e.g., "user:daniel")
    memory_namespace: str
    
    # Retrieved preferences from memory store
    user_preferences: dict | None
    
    # Flag indicating if memory should be updated after this interaction
    should_update_memory: bool
    
    # Final action taken (for evaluation and audit trail)
    final_action: str | None


def create_initial_state(
    message: str,
    memory_namespace: str = "user:default"
) -> AgentState:
    """
    Create an initial state for a new agent invocation.
    
    Args:
        message: The incoming operational message to process
        memory_namespace: The namespace for user/team preferences
        
    Returns:
        Initial AgentState with message and defaults
    """
    return AgentState(
        messages=[{"role": "user", "content": message}],
        triage_decision=None,
        clarification_question=None,
        pending_tool_call=None,
        human_feedback=None,
        memory_namespace=memory_namespace,
        user_preferences=None,
        should_update_memory=False,
        final_action=None,
    )
