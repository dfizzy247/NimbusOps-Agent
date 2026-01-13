"""Done node - terminal state for the agent graph."""

from src.state import AgentState


def done(state: AgentState) -> dict:
    """
    Terminal node for the agent graph.
    
    This node performs no operations and simply returns the state as-is.
    It serves as the end point for all graph execution paths.
    
    Args:
        state: Current agent state
        
    Returns:
        Empty dict (no state changes)
    """
    return {}
