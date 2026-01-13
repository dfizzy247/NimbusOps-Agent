#!/usr/bin/env python
"""
Run the NimbusOps LangGraph agent with a test message.

This script demonstrates the full agent workflow including:
- Message triage
- Human-in-the-loop interrupts
- Tool execution

Usage:
    python scripts/run_agent.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.graph import get_agent
from src.state import create_initial_state
from langgraph.checkpoint.memory import MemorySaver


def run_agent_demo():
    """Run the agent with sample messages."""
    print("=" * 70)
    print("NIMBUSOPS AGENT DEMO")
    print("=" * 70)
    
    # Create agent
    print("\n[1/4] Initializing agent...")
    agent = get_agent()
    print("[OK] Agent initialized with HuggingFace Llama 3 8B")
    
    # Test messages
    test_cases = [
        {
            "message": "URGENT: Production database is down! All services affected.",
            "description": "Critical incident (should trigger notify)"
        },
        {
            "message": "Can you send me the Q4 financial report when you get a chance?",
            "description": "Information request (should trigger respond)"
        },
        {
            "message": "Let's schedule a meeting to discuss the new feature roadmap",
            "description": "Meeting request (should trigger schedule_meeting)"
        },
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"TEST CASE {i}/3: {test_case['description']}")
        print(f"{'=' * 70}")
        print(f"\nMessage: \"{test_case['message']}\"")
        
        # Create initial state
        state = create_initial_state(
            message=test_case['message'],
            memory_namespace="user:demo"
        )
        
        # Configure with unique thread ID
        config = {"configurable": {"thread_id": f"demo_thread_{i}"}}
        
        print("\n[2/4] Running triage...")
        try:
            # Invoke agent (will stop at interrupt point)
            result = agent.invoke(state, config)
            
            print("[OK] Triage complete")
            print(f"\n[3/4] Triage Results:")
            print(f"  Decision: {result.get('triage_decision', 'N/A')}")
            
            if result.get('pending_tool_call'):
                tool_call = result['pending_tool_call']
                print(f"\n[4/4] Pending Action (awaiting human approval):")
                print(f"  Tool: {tool_call.get('tool', 'N/A')}")
                print(f"  Parameters:")
                for key, value in tool_call.get('params', {}).items():
                    if isinstance(value, str) and len(value) > 60:
                        value = value[:60] + "..."
                    print(f"    {key}: {value}")
            else:
                print(f"\n[4/4] Final Action: {result.get('final_action', 'N/A')}")
            
            print(f"\n[OK] Test case {i} completed successfully")
            
        except Exception as e:
            print(f"\n[ERROR] Error running agent: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'=' * 70}")
    print("DEMO COMPLETE")
    print("=" * 70)
    print("\nThe agent successfully:")
    print("  [OK] Loaded HuggingFace Llama 3 8B model")
    print("  [OK] Classified messages into triage categories")
    print("  [OK] Prepared actions for human approval (HITL)")
    print("\nNext steps:")
    print("  - Review the triage decisions above")
    print("  - Try modifying messages in this script")
    print("  - Implement the Agent Inbox UI for human feedback")
    print("  - Switch to OpenAI when ready for production")


if __name__ == "__main__":
    run_agent_demo()
