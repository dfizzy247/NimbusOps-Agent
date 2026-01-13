"""
Main LangGraph agent definition for NimbusOps.

This module defines the complete agent graph with:
- Memory loading
- Message triage
- Conditional routing
- HITL interrupt nodes
- Feedback handling
- Memory updates
"""

from typing import Literal

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from src.state import AgentState
from src.nodes.triage import triage_message
from src.nodes.memory import load_memory, update_memory
from src.nodes.interrupts import (
    notify_interrupt,
    draft_response,
    schedule_interrupt,
    clarify_interrupt,
)
from src.nodes.feedback_handler import handle_feedback
from src.nodes.done import done


def route_after_triage(state: AgentState) -> Literal[
    "done", "notify_interrupt", "draft_response", "schedule_interrupt", "clarify_interrupt"
]:
    """
    Route to appropriate node based on triage decision.
    
    Args:
        state: Current agent state with triage_decision
        
    Returns:
        Name of the next node to execute
    """
    decision = state.get("triage_decision")
    
    if decision == "ignore":
        return "done"
    elif decision == "notify":
        return "notify_interrupt"
    elif decision == "respond":
        return "draft_response"
    elif decision == "schedule_meeting":
        return "schedule_interrupt"
    elif decision == "clarify":
        return "clarify_interrupt"
    else:
        # Default to done for unknown decisions
        return "done"


def route_after_feedback(state: AgentState) -> Literal["update_memory", "done"]:
    """
    Route after feedback handling based on whether memory should be updated.
    
    Args:
        state: Current agent state with should_update_memory flag
        
    Returns:
        Name of the next node to execute
    """
    if state.get("should_update_memory"):
        return "update_memory"
    return "done"


def create_graph() -> StateGraph:
    """
    Create the NimbusOps agent graph.
    
    Graph Structure:
    ```
    load_memory → triage_message → router → {
        ignore → done
        notify → notify_interrupt → handle_feedback → router → {update_memory → done | done}
        respond → draft_response → handle_feedback → router → {update_memory → done | done}
        schedule → schedule_interrupt → handle_feedback → router → {update_memory → done | done}
        clarify → clarify_interrupt → handle_feedback → router → {update_memory → done | done}
    }
    ```
    
    Returns:
        Compiled StateGraph ready for invocation
    """
    # Create the graph builder
    builder = StateGraph(AgentState)
    
    # Add all nodes
    builder.add_node("load_memory", load_memory)
    builder.add_node("triage_message", triage_message)
    builder.add_node("notify_interrupt", notify_interrupt)
    builder.add_node("draft_response", draft_response)
    builder.add_node("schedule_interrupt", schedule_interrupt)
    builder.add_node("clarify_interrupt", clarify_interrupt)
    builder.add_node("handle_feedback", handle_feedback)
    builder.add_node("update_memory", update_memory)
    builder.add_node("done", done)
    
    # Set entry point
    builder.set_entry_point("load_memory")
    
    # Add edges
    # Memory load → Triage
    builder.add_edge("load_memory", "triage_message")
    
    # Triage → Router (conditional)
    builder.add_conditional_edges(
        "triage_message",
        route_after_triage,
        {
            "done": "done",
            "notify_interrupt": "notify_interrupt",
            "draft_response": "draft_response",
            "schedule_interrupt": "schedule_interrupt",
            "clarify_interrupt": "clarify_interrupt",
        }
    )
    
    # All interrupt nodes → Feedback handler
    builder.add_edge("notify_interrupt", "handle_feedback")
    builder.add_edge("draft_response", "handle_feedback")
    builder.add_edge("schedule_interrupt", "handle_feedback")
    builder.add_edge("clarify_interrupt", "handle_feedback")
    
    # Feedback handler → Router (conditional)
    builder.add_conditional_edges(
        "handle_feedback",
        route_after_feedback,
        {
            "update_memory": "update_memory",
            "done": "done",
        }
    )
    
    # Memory update → Done
    builder.add_edge("update_memory", "done")
    
    # Done → END
    builder.add_edge("done", END)
    
    return builder


def compile_graph(checkpointer=None, interrupt_before_feedback: bool = True):
    """
    Compile the graph with optional checkpointer and interrupt configuration.
    
    Args:
        checkpointer: Optional checkpointer for state persistence.
                     If None, uses MemorySaver for in-memory persistence.
        interrupt_before_feedback: If True, interrupt before handle_feedback node
                                  to allow human review. Set to False for testing.
                     
    Returns:
        Compiled graph ready for invocation
    """
    builder = create_graph()
    
    if checkpointer is None:
        checkpointer = MemorySaver()
    
    # Configure interrupt points for HITL
    # Interrupt before handle_feedback so human can review pending_tool_call
    interrupt_before = ["handle_feedback"] if interrupt_before_feedback else []
    
    return builder.compile(
        checkpointer=checkpointer,
        interrupt_before=interrupt_before,
    )


# Create default compiled graph
def get_agent():
    """
    Get the default compiled agent graph.
    
    Returns:
        Compiled agent graph with in-memory checkpointing
    """
    return compile_graph()
