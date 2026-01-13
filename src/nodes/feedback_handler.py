"""Feedback handler node for processing human responses."""

from src.state import AgentState
from src.tools.mock_tools import (
    write_email,
    schedule_meeting,
    ask_question,
)


def handle_feedback(state: AgentState) -> dict:
    """
    Process human feedback from interrupt and execute approved actions.
    
    This node handles all four types of human responses:
    - accept: Execute the proposed action as-is
    - edit: Execute with modified parameters
    - feedback: Learn from feedback without executing
    - ignore: Cancel the action
    
    No HITL required (this processes feedback after interrupt).
    
    Args:
        state: Current agent state with human_feedback and pending_tool_call
        
    Returns:
        Updated state with final_action and should_update_memory flag
    """
    feedback = state.get("human_feedback") or {}
    pending_tool_call = state.get("pending_tool_call") or {}
    
    action = feedback.get("action", "ignore")
    tool_name = pending_tool_call.get("tool")
    tool_args = pending_tool_call.get("tool_args", {})
    
    result = {
        "should_update_memory": False,
        "final_action": None,
        "pending_tool_call": None,  # Clear pending tool call
        "human_feedback": None,      # Clear feedback
    }
    
    if action == "accept":
        # Execute tool with original parameters
        execution_result = _execute_tool(tool_name, tool_args)
        result["final_action"] = f"executed_{tool_name}"
        
    elif action == "edit":
        # Execute tool with edited parameters
        edited_params = feedback.get("edited_params", {})
        merged_args = {**tool_args, **edited_params}
        execution_result = _execute_tool(tool_name, merged_args)
        result["final_action"] = f"executed_{tool_name}_edited"
        result["should_update_memory"] = True  # Learn from the edit
        
    elif action == "feedback":
        # Don't execute, but learn from feedback
        result["final_action"] = "feedback_received"
        result["should_update_memory"] = True
        
    elif action == "ignore":
        # Cancel the action
        result["final_action"] = "ignored_by_human"
        # Optionally learn from rejection
        if feedback.get("content"):
            result["should_update_memory"] = True
    
    return result


def _execute_tool(tool_name: str, tool_args: dict) -> dict:
    """
    Execute a tool by name with given arguments.
    
    Args:
        tool_name: Name of the tool to execute
        tool_args: Arguments to pass to the tool
        
    Returns:
        Tool execution result
    """
    tool_map = {
        "write_email": write_email,
        "schedule_meeting": schedule_meeting,
        "ask_question": ask_question,
        "notify": _handle_notification,
    }
    
    tool_func = tool_map.get(tool_name)
    if not tool_func:
        return {"status": "error", "message": f"Unknown tool: {tool_name}"}
    
    try:
        # For LangChain tools, invoke with the args
        if hasattr(tool_func, "invoke"):
            return tool_func.invoke(tool_args)
        else:
            return tool_func(**tool_args)
    except Exception as e:
        return {"status": "error", "message": str(e)}


def _handle_notification(message: str, original_content: str = "") -> dict:
    """
    Handle notification delivery (mock implementation).
    
    Args:
        message: Formatted notification message
        original_content: Original message content
        
    Returns:
        Notification status
    """
    print(f"[NOTIFICATION] {message}")
    return {
        "status": "delivered",
        "message": message,
    }
