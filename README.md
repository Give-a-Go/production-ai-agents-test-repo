# Production Research Agent Template

A simple, modular production-ready research agent built with Google ADK. This template demonstrates best practices for evals, observability, and error handling.

## Features

- **Multi-agent architecture**: Coordinator → Researcher → Synthesizer
- **Production observability**: Unified observability with PostHog (structured logging + analytics)
- **Comprehensive evals**: 3 test cases with trajectory and response validation
- **Resilience patterns**: Retry logic, guardrails, and error handling
- **Mock tools**: Works out-of-the-box, easy to swap for real APIs

## Quick Start

### 1. Setup

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY (get free key at https://aistudio.google.com)
```

### 2. Run the Agent

```bash
# Interactive CLI
adk run .

# Or use the visual debugger (recommended)
adk web .
# Open http://localhost:8000 and select the coordinator agent
```

### 3. Run Evals

```bash
# Run evals with detailed results
adk eval . evals/evalset1.evalset.json \
  --config_file_path=evals/test_config.json \
  --print_detailed_results
```

### 4. Run Pytest (for CI/CD)

```bash
pytest test_evals.py -v
```

## Architecture

```
User Query → Coordinator → Researcher (search + fetch) → Synthesizer (summarize + cite)
                ↓
         [Evals check: search → fetch → synthesize trajectory]
```

### Agents

- **Coordinator**: Routes tasks between sub-agents
- **Researcher**: Searches web and fetches content
- **Synthesizer**: Creates summaries with citations

### Tools

- `search_web`: Mock web search (returns results based on keywords)
- `fetch_url`: Mock URL fetcher (returns content based on URL patterns)
- `extract_key_points`: Extract main points from text
- `synthesize_summary`: Create summary with citations
- `analyze_quality`: Check output quality metrics

## Observability

### PostHog (Unified Observability)

PostHog provides both structured logging and product analytics in a single platform.

**Structured Logs:**
Every tool call is logged with:
- Timestamp, severity, latency
- Agent name, tool name, session ID
- Token counts (when available)
- Model information

**Analytics Events:**
Tracks:
- LLM generations (model, tokens, latency, cost)
- Tool executions (success/failure rates)
- Agent handoffs (routing patterns)
- Log entries (structured system logs)

Configure via environment:
```bash
POSTHOG_API_KEY=your_key
POSTHOG_HOST=https://eu.posthog.com
```

All events are sent to PostHog where you can:
- Build dashboards for monitoring
- Set up alerts for errors
- Analyze agent performance patterns
- Track token usage and costs

## Resilience Patterns

All tools include:

1. **Retry with backoff**: 3 attempts with exponential delay
2. **Input validation**: Guards against prompt injection and long inputs
3. **Output validation**: Ensures citations and reasonable length
4. **Max steps**: Prevents infinite loops on agents
5. **Fallback defaults**: Graceful degradation for non-critical failures

## Customizing the Template

### Adding a New Tool

1. Create tool in `tools/` directory:
```python
from tools.logging_utils import setup_logger, log_tool_call
from tools.resilience import retry_with_backoff

logger = setup_logger(__name__)

@log_tool_call(logger, "agent_name")
@retry_with_backoff(retries=3)
def my_tool(input: str) -> dict:
    """Tool description for ADK."""
    return {"result": "success"}
```

2. Add to agent in `agents/`:
```python
from tools import my_tool

agent = Agent(
    tools=[..., my_tool],
    # ...
)
```

### Adding a New Sub-Agent

1. Create agent in `agents/new_agent.py`
2. Import in `agents/coordinator.py`
3. Add to coordinator's `sub_agents` list

### Adding Eval Test Cases

Edit `evals/evalset1.evalset.json`:
```json
{
  "id": "test_new",
  "input": "Your test query",
  "expected_trajectory": [{"tool_name": "search_web"}],
  "expected_response": "Expected answer"
}
```

## Eval Criteria

Configured in `evals/test_config.json`:

- **Trajectory score (≥0.8)**: Agent must use tools in expected order
- **Response match (≥0.5)**: Word overlap with golden answer
- **Semantic match v2 (≥0.7)**: LLM judge for meaning equivalence

## Project Structure

```
.
├── agent.py                    # ADK entry point
├── requirements.txt            # Dependencies
├── .env.example               # Environment template
├── README.md                  # This file
├── tools/
│   ├── __init__.py
│   ├── logging_utils.py       # PostHog logging & analytics
│   ├── resilience.py          # Retry, guardrails, validation
│   ├── search.py              # Web search tool
│   ├── fetch.py               # URL fetch tool
│   └── analyze.py             # Analysis tools
├── agents/
│   ├── __init__.py
│   ├── coordinator.py         # Root agent
│   ├── researcher.py          # Search + fetch agent
│   └── synthesizer.py         # Summary + citations agent
└── evals/
    ├── test_config.json       # Eval thresholds
    ├── evalset1.evalset.json  # Test cases
    └── test_evals.py          # Pytest integration
```

## Production Checklist

Before deploying:

- [ ] Replace mock tools with real APIs (search, fetch)
- [ ] Set up PostHog for observability (logging + analytics)
- [ ] Add more eval test cases for your domain
- [ ] Set up CI/CD to run `pytest test_evals.py`
- [ ] Configure `max_steps` limits appropriate for your use case
- [ ] Review and customize guardrails for your domain
- [ ] Add cost monitoring (token tracking)

## Resources

- [Google ADK Docs](https://google.github.io/adk-docs/)
- [ADK Eval Guide](https://google.github.io/adk-docs/evaluate/)
- [PostHog AI Engineering](https://posthog.com/docs/ai-engineering)

## License

MIT - Use as a template for your own production agents.
