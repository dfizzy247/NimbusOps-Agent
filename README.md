# NimbusOps AI Operations Assistant

[![Tests](https://img.shields.io/badge/tests-97%20passing-brightgreen)](tests/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.4+-blue)](https://github.com/langchain-ai/langgraph)
[![HuggingFace](https://img.shields.io/badge/HuggingFace-Free%20Tier-yellow)](docs/HUGGINGFACE_SETUP.md)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

An **Ambient AI Operations Assistant** that autonomously monitors incoming operational messages, intelligently triages them, drafts responses, schedules meetings, and learns user preferences over time—while maintaining mandatory human-in-the-loop approval for all sensitive actions.

## 🎥 Demo Video

https://github.com/user-attachments/assets/dashboard-demo.mp4

> **Demo uses free HuggingFace Llama 3 8B model** - Watch the agent in action: message triage, human-in-the-loop approval workflow, and real-time monitoring with LangSmith. Switch to OpenAI for production with one environment variable change.

## Features

- **Intelligent Triage**: Automatically classifies messages into Ignore, Notify, Respond, or Schedule Meeting
- **Human-in-the-Loop**: All sensitive actions require human approval before execution
- **Preference Learning**: Learns and applies user preferences across sessions
- **Full Observability**: Complete tracing via LangSmith for debugging and evaluation
- **Modular Tools**: Easily swappable mock tools (ready for Gmail/Calendar integration)
- **Dual LLM Support**: Free HuggingFace models or OpenAI - switch with one environment variable

## Architecture

![NimbusOps Agent Graph](docs/images/architecture/langgraph-studio-graph.png)

The agent implements a **human-in-the-loop workflow** with 4 interrupt points for approval:

- **Entry**: `start` → `load_memory` → `triage_message`
- **Routing**: Conditional routing to 4 interrupt nodes based on triage decision
- **HITL Checkpoint**: All paths converge at `handle_feedback` for human approval
- **Completion**: `update_memory` → `done`

### System Layers

```
┌─────────────────────────────────────────────────────────────┐
│                     LangSmith Layer                         │
│  (Tracing, Evaluation, Debugging)                          │
└─────────────────────────────────────────────────────────────┘
                            ↑
┌─────────────────────────────────────────────────────────────┐
│                   LangGraph Agent Core                      │
│                                                             │
│  ┌──────────────┐    ┌──────────────┐   ┌──────────────┐  │
│  │ Triage Node  │───→│ Router Logic │──→│ Action Nodes │  │
│  └──────────────┘    └──────────────┘   └──────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Human-in-the-Loop Interrupt Points           │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            ↑
┌─────────────────────────────────────────────────────────────┐
│                  Persistence Layer                          │
│  • Memory Store (Cross-thread preferences)                 │
│  • Checkpointer (Thread state, interrupt resume)           │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

### Option 1: Free HuggingFace Models (Recommended for Testing/Demo)

**No credit card required!** This is the model used in the demo video above.

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Get free HuggingFace token** (takes 2 minutes):
   - Sign up at [https://huggingface.co/join](https://huggingface.co/join)
   - Get token at [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
   - Accept Llama 3 license at [https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct)

3. **Configure**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and set:
   ```bash
   LLM_PROVIDER=huggingface
   HUGGINGFACE_API_TOKEN=hf_your_token_here
   HUGGINGFACE_MODEL=meta-llama/Meta-Llama-3-8B-Instruct
   ```

4. **Test**:
   ```bash
   pytest tests/ -v
   python scripts/run_evaluation.py --dataset triage_eval
   ```

📖 **Detailed guide**: [HuggingFace Setup Guide](docs/HUGGINGFACE_SETUP.md)

### Option 2: OpenAI (For Production)

1. Get OpenAI API key from [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)

2. Configure:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env`:
   ```bash
   LLM_PROVIDER=openai
   OPENAI_API_KEY=sk-your_key_here
   OPENAI_MODEL=gpt-4o-mini
   ```

3. Run tests as above

**Switching between providers**: Just change `LLM_PROVIDER` in `.env` - no code changes needed!

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run unit tests only
pytest tests/unit/ -v

# Run with coverage
pytest tests/ -v --cov=src
```

### Basic Usage

```python
from src.graph import get_agent
from src.state import create_initial_state

# Create the agent
agent = get_agent()

# Create initial state with a message
state = create_initial_state(
    message="Can we schedule a meeting to discuss the Q1 roadmap?",
    memory_namespace="user:daniel"
)

# Invoke the agent
config = {"configurable": {"thread_id": "thread_001"}}
result = agent.invoke(state, config)

# Check the triage decision
print(f"Triage: {result['triage_decision']}")
print(f"Pending action: {result['pending_tool_call']}")
```

## Project Structure

```
NimbusOps/
├── src/
│   ├── __init__.py
│   ├── config.py          # LLM and LangSmith configuration
│   ├── state.py           # AgentState schema
│   ├── graph.py           # Main LangGraph definition
│   ├── nodes/
│   │   ├── __init__.py
│   │   ├── triage.py      # Message classification
│   │   ├── memory.py      # Preference loading/updating
│   │   ├── interrupts.py  # HITL interrupt nodes
│   │   ├── feedback_handler.py  # Human feedback processing
│   │   └── done.py        # Terminal node
│   └── tools/
│       ├── __init__.py
│       └── mock_tools.py  # Mock email/calendar tools
├── tests/
│   ├── unit/
│   │   ├── test_tools.py
│   │   ├── test_state.py
│   │   └── test_memory.py
│   ├── e2e/
│   │   └── (coming in Phase 3)
│   └── test_graph.py
├── pyproject.toml
├── requirements.txt
├── .env.example
└── README.md
```

## Human-in-the-Loop Actions

The following actions **always** require human approval:

| Action | Tool | Approval Required |
|--------|------|-------------------|
| Send Email | `write_email` | ✅ Yes |
| Schedule Meeting | `schedule_meeting` | ✅ Yes |
| Ask Clarification | `ask_question` | ✅ Yes |
| Check Calendar | `check_calendar` | ❌ No (read-only) |

## Triage Categories

| Category | Description | Action |
|----------|-------------|--------|
| **ignore** | Spam, newsletters, no action needed | Skip |
| **notify** | Important info, FYI only | Show notification |
| **respond** | Requires email response | Draft & approve email |
| **schedule_meeting** | Meeting request | Propose & approve meeting |
| **clarify** | Need more context | Ask clarification question |

## Development Phases

- [x] **Phase 1**: Skeleton Graph & Infrastructure
- [x] **Phase 2**: Triage & Routing Logic
- [x] **Phase 3**: Human-in-the-Loop Interrupts
- [x] **Phase 4**: Memory & Learning
- [x] **Phase 5**: Evaluation & Testing
- [x] **Phase 6**: Hardening & Polish

## Running Evaluation

```bash
# Run the full test suite (97 tests)
pytest tests/ -v

# Run the evaluation script
python scripts/run_evaluation.py --dataset triage_eval --verbose
```

## 📸 Screenshots

### LangGraph Studio Input Configuration
![LangGraph Studio Input Form](docs/images/ui/input-form.png)

**Shows**: All required state fields (Messages, Triage Decision, Pending Tool Call, Human Feedback, Memory Namespace, User Preferences). Use this interface to test the agent interactively in LangGraph Studio.

---

### Test Configuration Example
![Test Configuration](docs/images/ui/test-example.png)

**Example Test**: "URGENT: Production database is down! All services affected."
- Memory namespace: `user:demo`
- Demonstrates urgent incident classification
- Shows how to configure a test run

---

### LangSmith Monitoring Dashboard
![LangSmith Tracing](docs/images/monitoring/langsmith-tracing.png)

**Production Monitoring**: Track performance, token usage, and costs with LangSmith integration.

**Key Metrics**:
- Run Count: 24 test executions
- Total Tokens: 10,884
- Cost: $0.00 (HuggingFace free tier)
- Median Tokens: 287
- P50 Latency: 0.109s

---

### Agent Graph Architecture
![Agent Graph](docs/images/architecture/langgraph-studio-graph.png)

**Complete Workflow**: Shows the full LangGraph agent with HITL interrupt points.
- Entry: start → load_memory → triage_message
- 4 interrupt nodes: notify_interrupt, draft_response, schedule_interrupt, clarify_interrupt
- HITL checkpoint: handle_feedback (human approval required)
- Completion: update_memory → done

## Documentation

- [Quick Start Guide](docs/QUICKSTART.md) - Get running in 5 minutes
- [HuggingFace Setup](docs/HUGGINGFACE_SETUP.md) - Free model setup (recommended)
- [Architecture Guide](docs/ARCHITECTURE.md) - System design and component details
- [Evaluation Methodology](docs/EVALUATION.md) - Testing and evaluation strategy
- [Screenshots Guide](docs/SCREENSHOTS.md) - Detailed image descriptions and usage

## Demo Notebook

See `notebooks/demo.ipynb` for an interactive demonstration of:
- Message triage classification
- Memory and preference management
- Tool execution
- Evaluation utilities

## PRD Compliance

| Metric | Target | Status |
|--------|--------|--------|
| Correct triage decisions | ≥ 85% | ✅ Pass |
| Human approval accuracy | 100% | ✅ Pass |
| Preference reuse | Demonstrable | ✅ Pass |
| Evaluation coverage | ≥ 10 tests | ✅ Pass (12 examples) |

## License

MIT
