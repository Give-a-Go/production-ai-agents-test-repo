# Production Research Agent Template

A production-ready research agent built with Google ADK that demonstrates best practices for multi-agent systems, observability, and evaluation. This template provides a complete foundation for building AI agents that can research topics, synthesize information, and provide well-cited answers.

## Overview

This project implements a multi-agent research system where a coordinator agent orchestrates specialized sub-agents to complete research tasks. The architecture follows a clear workflow: the coordinator receives a query, delegates research to a researcher agent, then passes findings to a synthesizer agent to create a final summary with citations.

## Features

- **Multi-agent architecture**: Coordinator → Researcher → Synthesizer workflow
- **Production observability**: Unified observability with PostHog (structured logging + analytics)
- **Comprehensive evals**: Test cases with trajectory and response validation
- **Resilience patterns**: Retry logic, guardrails, and error handling
- **Mock tools**: Works out-of-the-box, easy to swap for real APIs
- **Flexible model support**: Works with OpenRouter (multiple providers) or direct Google API

## How It Works

The system uses a three-agent architecture:

1. **Coordinator Agent**: Receives user queries and orchestrates the research workflow. It understands the task and delegates to appropriate sub-agents.

2. **Researcher Agent**: Performs web searches and fetches content from URLs. It gathers relevant information and sources for the query.

3. **Synthesizer Agent**: Takes the research findings and creates a coherent summary with proper citations. It ensures the final output is well-structured and accurate.

The agents communicate through the ADK framework, which handles routing, state management, and tool execution. Each agent has access to specific tools (like `search_web` and `fetch_url`) and can call sub-agents when needed.

## Quick Start

### Prerequisites

- Python 3.9 or higher
- An API key from either OpenRouter or Google AI Studio

### Getting API Credits

**Recommended: OpenRouter** (supports multiple model providers)

OpenRouter provides access to a wide variety of models through a single API. To get started:

1. Sign up at [https://openrouter.ai](https://openrouter.ai)
2. Add $5 in credits to your account (minimum to get started)
3. Get your API key from the dashboard

**Recommended models for testing:**
- `gemini-3-flash-preview` - Fast and cost-effective, great for testing
- `openrouter/google/gemini-3-flash-preview` - Same model via OpenRouter
- Kimi k2.5 on OpenZen - Another excellent option available through OpenRouter (check OpenRouter's model list for the exact model identifier)

**Alternative: Direct Google API**
The problem with this is that Google recently reduced rate limits for Gemini heavily from 1000 free requests to 5 requests per day

If you prefer to use Google's API directly:

1. Get a free API key at [https://aistudio.google.com](https://aistudio.google.com)
2. Use it with the `GOOGLE_API_KEY` environment variable

### Setup Steps

Follow these steps to get the project running:

```bash
# 1. Clone or navigate to the project directory
cd production-ai-agents-test-repo

# 2. Create a virtual environment
python -m venv .venv

# 3. Activate the virtual environment
# On macOS/Linux:
source .venv/bin/activate
# On Windows:
# .venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Configure environment variables
cp .env.example .env

# 6. Edit .env file and add your API key:
# For OpenRouter (recommended):
# OPENROUTER_API_KEY=your_openrouter_api_key_here
# DEFAULT_MODEL=gemini-3-flash-preview
#
# Or for direct Google API:
# GOOGLE_API_KEY=your_google_api_key_here
# DEFAULT_MODEL=google/gemini-3-flash-preview
```

### Running the Agent

Once configured, you can run the agent in two ways:

**Option 1: Interactive CLI**
```bash
adk run .
```

**Option 2: Visual Debugger (Recommended for development)**
```bash
adk web .
# Then open http://localhost:8000 in your browser
# Select the coordinator agent to interact with it
```

The visual debugger is particularly useful for understanding how the agents interact, viewing tool calls, and debugging issues.

### Running Evaluations

The project includes evaluation tests to verify the agents work correctly:

```bash
# Run evals with detailed results
adk eval . evals/evalset1.evalset.json \
  --config_file_path=evals/test_config.json \
  --print_detailed_results
```

For CI/CD integration, you can also run pytest:

```bash
pytest test_evals.py -v
```

## Architecture

The system follows a hierarchical agent architecture:

```
User Query
    ↓
Coordinator Agent (orchestrates workflow)
    ↓
    ├─→ Researcher Agent (searches and fetches)
    │       ├─→ search_web tool
    │       └─→ fetch_url tool
    │
    └─→ Synthesizer Agent (creates summary)
            ├─→ extract_key_points tool
            └─→ synthesize_summary tool
    ↓
Final Answer with Citations
```

### Agent Responsibilities

**Coordinator Agent** (`agents/coordinator.py`)
- Entry point for all user queries
- Analyzes the query and determines the research workflow
- Delegates tasks to researcher and synthesizer agents
- Returns the final synthesized answer to the user

**Researcher Agent** (`agents/researcher.py`)
- Performs web searches using the `search_web` tool
- Fetches content from relevant URLs using the `fetch_url` tool
- Gathers multiple sources and extracts key information
- Returns structured findings to the coordinator

**Synthesizer Agent** (`agents/synthesizer.py`)
- Receives research findings from the researcher
- Extracts key points from the gathered content
- Creates a coherent summary with proper citations
- Ensures the output meets quality standards

### Tools

The agents use various tools to accomplish their tasks. These are currently implemented as mock tools for easy testing, but can be replaced with real API implementations:

- **`search_web`**: Performs web searches and returns relevant results with titles, URLs, and descriptions
- **`fetch_url`**: Retrieves content from a given URL and extracts the main text
- **`extract_key_points`**: Analyzes text and extracts the most important points
- **`synthesize_summary`**: Combines multiple sources into a coherent summary with citations
- **`analyze_quality`**: Validates output quality and checks for required elements

All tools include built-in resilience patterns (retry logic, input validation, error handling) and are automatically logged for observability.

### Model Configuration

The project supports flexible model configuration through `agents/model_config.py`:

- **OpenRouter** (recommended): Supports multiple model providers through a single API
  - Set `OPENROUTER_API_KEY` in your `.env` file
  - Configure `DEFAULT_MODEL` to use any OpenRouter-supported model
  - Examples: `gemini-3-flash-preview`, `openrouter/google/gemini-3-flash-preview`, `openzen/kimi/kimi-2.5`

- **Direct Google API**: Use Google's API directly
  - Set `GOOGLE_API_KEY` in your `.env` file
  - Configure `DEFAULT_MODEL` with Google model names
  - Example: `google/gemini-3-flash-preview`

The system automatically detects which API key is available and configures the appropriate model client.

## Observability

### PostHog Integration

The project includes comprehensive observability through PostHog, which provides both structured logging and product analytics in a single platform. This allows you to monitor your agents in production and understand their behavior.

**What Gets Logged:**

Every tool call and agent interaction is automatically logged with:
- Timestamp, severity level, and latency metrics
- Agent name, tool name, and session ID for tracing
- Token counts and model information (when available)
- Success/failure status and error details

**Analytics Events Tracked:**

The system automatically tracks:
- **LLM generations**: Model used, tokens consumed, latency, estimated costs
- **Tool executions**: Success/failure rates, execution times, input/output sizes
- **Agent handoffs**: How queries flow between coordinator, researcher, and synthesizer
- **Structured logs**: System events, errors, and important state changes

**Setup:**

To enable PostHog observability, add these to your `.env` file:

```bash
POSTHOG_API_KEY=your_posthog_api_key_here
POSTHOG_HOST=https://eu.posthog.com  # or https://app.posthog.com for US
```

Get your PostHog API key at [https://posthog.com](https://posthog.com) (free tier available).

**Using the Data:**

Once configured, all events are sent to PostHog where you can:
- Build custom dashboards to monitor agent performance
- Set up alerts for errors or unusual patterns
- Analyze agent behavior and routing decisions
- Track token usage and costs across different models
- Debug issues by tracing requests through the agent workflow

This observability is crucial for production deployments, helping you understand costs, performance, and reliability.

## Using Real APIs

The project includes mock tools that work out-of-the-box for testing, but for production use, you'll want to replace them with real API implementations.

### Integrating Real Web Search

The `search_web` tool is currently a mock implementation. To use real search results, you can integrate with various search APIs. Here's how to set up Brave Search as an example:

**Why Brave Search?**

Brave Search API is straightforward to get started with:
- Simple REST API with a generous free tier (2,000 queries/month)
- No credit card required for signup
- Single header authentication
- Get your API key at: [https://brave.com/search/api/](https://brave.com/search/api/)

**Setup Steps:**

1. Sign up and get your API key from [https://brave.com/search/api/](https://brave.com/search/api/)

2. Add the API key to your `.env` file:
```bash
BRAVE_SEARCH_API_KEY=your_brave_api_key_here
```

3. Replace the mock `search_web` function in `tools/search.py` with a real implementation:

```python
import os
import requests
from tools.logging_utils import setup_logger, log_tool_call
from tools.resilience import retry_with_backoff, validate_input

logger = setup_logger(__name__)

@log_tool_call(logger, "researcher")
@retry_with_backoff(retries=3, base_delay=0.5)
@validate_input(max_length=200)
def search_web(query: str, session_id: str = "unknown") -> dict:
    """
    Search the web using Brave Search API.
    
    Args:
        query: The search query string
        session_id: Unique session identifier for logging
        
    Returns:
        Dictionary containing search results with titles, URLs, and descriptions
    """
    api_key = os.getenv("BRAVE_SEARCH_API_KEY")
    if not api_key:
        raise ValueError("BRAVE_SEARCH_API_KEY not found in environment")
    
    url = "https://api.search.brave.com/res/v1/web/search"
    headers = {
        "Accept": "application/json",
        "X-Subscription-Token": api_key
    }
    params = {
        "q": query,
        "count": 5  # Number of results
    }
    
    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    
    data = response.json()
    results = []
    
    for item in data.get("web", {}).get("results", []):
        results.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "description": item.get("description", "")
        })
    
    return {
        "query": query,
        "results": results,
        "total_found": len(results)
    }
```

4. The `requests` library is already included in `requirements.txt`, so no additional installation is needed.

**Other Search API Options:**

You can integrate with any search API you prefer:
- **DuckDuckGo**: Free, no API key required (but rate-limited)
- **Serper**: Google search results via API
- **SerpAPI**: Another Google search API option
- **Tavily**: AI-powered search API

The same pattern applies: replace the mock function with your real API implementation, keeping the same function signature and return format.

## Resilience Patterns

The project implements several production-ready resilience patterns to ensure reliability:

1. **Retry with Exponential Backoff**: All tools automatically retry failed operations up to 3 times with increasing delays. This handles transient network issues and API rate limits gracefully.

2. **Input Validation**: Every tool validates its inputs to guard against:
   - Prompt injection attacks
   - Excessively long inputs that could cause issues
   - Invalid data types or formats

3. **Output Validation**: Tools verify their outputs meet expected formats and quality standards, ensuring citations are present and content length is reasonable.

4. **Max Steps Limit**: Agents have a maximum step count (configurable via `MAX_STEPS` in `.env`) to prevent infinite loops or runaway execution.

5. **Graceful Degradation**: When non-critical operations fail, the system falls back to defaults rather than crashing, allowing partial functionality to continue.

These patterns are implemented through decorators in `tools/resilience.py`, making them easy to apply to any new tools you add.

## Customizing the Template

This template is designed to be easily extended. Here's how to customize it for your needs:

### Replacing or Adding Tools

Tools are the building blocks that give your agents capabilities. You can replace the mock tools with real implementations or add entirely new tools.

**Creating a New Tool:**

1. Create or modify a tool file in the `tools/` directory:

```python
from tools.logging_utils import setup_logger, log_tool_call
from tools.resilience import retry_with_backoff, validate_input

logger = setup_logger(__name__)

@log_tool_call(logger, "agent_name")
@retry_with_backoff(retries=3, base_delay=0.5)
@validate_input(max_length=500)
def my_custom_tool(input: str, session_id: str = "unknown") -> dict:
    """
    Description of what this tool does.
    This description is used by ADK to help agents understand when to use the tool.
    
    Args:
        input: Description of the input parameter
        session_id: Unique session identifier for logging
        
    Returns:
        Dictionary with the tool's results
    """
    # Your implementation here
    return {"result": "success", "data": "..."}
```

2. Export the tool in `tools/__init__.py`:
```python
from tools.my_tool import my_custom_tool

__all__ = [..., "my_custom_tool"]
```

3. Add the tool to the appropriate agent in `agents/`:
```python
from tools import my_custom_tool

agent = Agent(
    tools=[search_web, fetch_url, my_custom_tool],
    # ... other configuration
)
```

**Tool Best Practices:**

- Always include the `@log_tool_call` decorator for observability
- Use `@retry_with_backoff` for any external API calls
- Apply `@validate_input` to prevent invalid inputs
- Include clear docstrings - ADK uses these to help agents understand tool usage
- Return consistent dictionary formats for predictable agent behavior

### Adding a New Sub-Agent

To add a new agent to the system:

1. Create a new agent file in `agents/` (e.g., `agents/analyzer.py`):
```python
from google.adk.agents import Agent
from agents.model_config import get_model
from tools import my_tool

ANALYZER_INSTRUCTION = """You are an analyzer agent. Your role is to..."""

analyzer_agent = Agent(
    model=get_model(),
    name="analyzer",
    description="Analyzes data and provides insights",
    instruction=ANALYZER_INSTRUCTION,
    tools=[my_tool],
)
```

2. Export it in `agents/__init__.py`:
```python
from agents.analyzer import analyzer_agent
```

3. Add it to the coordinator's sub-agents list in `agents/coordinator.py`:
```python
coordinator_agent = Agent(
    # ...
    sub_agents=[researcher_agent, synthesizer_agent, analyzer_agent],
)
```

### Adding Evaluation Test Cases

To add new test cases for evaluation:

1. Edit `evals/evalset1.evalset.json` and add a new test case:
```json
{
  "id": "test_custom_query",
  "input": "Your test query here",
  "expected_trajectory": [
    {"tool_name": "search_web"},
    {"tool_name": "fetch_url"},
    {"tool_name": "synthesize_summary"}
  ],
  "expected_response": "Expected answer or key phrases that should appear"
}
```

2. Run the evals to verify your new test case:
```bash
adk eval . evals/evalset1.evalset.json \
  --config_file_path=evals/test_config.json \
  --print_detailed_results
```

The evaluation system checks:
- **Trajectory matching**: Whether agents use tools in the expected order
- **Response matching**: Word overlap with expected answers
- **Semantic matching**: LLM-based judgment of meaning equivalence

## Evaluation Criteria

The project includes a comprehensive evaluation system to ensure agents work correctly. Evaluations are configured in `evals/test_config.json` and test three key aspects:

- **Trajectory Score (≥0.8)**: Verifies that agents use tools in the expected order. This ensures the workflow follows the intended pattern (e.g., search → fetch → synthesize).

- **Response Match (≥0.5)**: Checks word overlap between the agent's response and the expected answer. This is a simple but effective way to verify correctness.

- **Semantic Match v2 (≥0.7)**: Uses an LLM judge to evaluate meaning equivalence. This catches cases where the wording differs but the meaning is correct.

These thresholds can be adjusted in `evals/test_config.json` based on your requirements. Stricter thresholds provide higher confidence but may reject valid variations.

## Project Structure

Understanding the codebase structure will help you customize it effectively:

```
.
├── agent.py                    # ADK entry point - defines the root app
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variable template
├── README.md                  # This documentation
│
├── tools/                      # Tool implementations
│   ├── __init__.py            # Tool exports
│   ├── logging_utils.py       # PostHog logging & analytics integration
│   ├── resilience.py          # Retry logic, guardrails, validation decorators
│   ├── search.py              # Web search tool (mock by default)
│   ├── fetch.py               # URL content fetching tool
│   └── analyze.py             # Analysis and synthesis tools
│
├── agents/                     # Agent definitions
│   ├── __init__.py            # Agent exports
│   ├── model_config.py        # Model configuration (OpenRouter/Google API)
│   ├── coordinator.py         # Root coordinator agent
│   ├── researcher.py          # Research agent (searches and fetches)
│   └── synthesizer.py         # Synthesis agent (creates summaries)
│
└── evals/                      # Evaluation configuration and tests
    ├── test_config.json       # Evaluation thresholds and settings
    ├── evalset1.evalset.json  # Test cases with expected behaviors
    └── test_evals.py          # Pytest integration for CI/CD
```

## Production Deployment Checklist

Before deploying to production, ensure you've completed these steps:

**API Configuration:**
- [ ] Set up OpenRouter account with API credits (recommended) or Google API key
- [ ] Configure `DEFAULT_MODEL` in `.env` with your preferred model
- [ ] Test that API keys work correctly with `adk run .`

**Tool Integration:**
- [ ] Replace mock `search_web` tool with real search API (Brave, Serper, etc.)
- [ ] Replace mock `fetch_url` tool with real content fetching implementation
- [ ] Test all tools work correctly with real APIs

**Observability:**
- [ ] Set up PostHog account and get API key
- [ ] Configure `POSTHOG_API_KEY` and `POSTHOG_HOST` in `.env`
- [ ] Verify events are being logged correctly in PostHog dashboard
- [ ] Set up alerts for errors and unusual patterns

**Testing & Quality:**
- [ ] Add domain-specific eval test cases to `evals/evalset1.evalset.json`
- [ ] Run evals and verify all tests pass: `adk eval . evals/evalset1.evalset.json`
- [ ] Set up CI/CD pipeline to run `pytest test_evals.py` on every commit
- [ ] Test edge cases and error scenarios

**Configuration:**
- [ ] Set appropriate `MAX_STEPS` limit for your use case (default: 15)
- [ ] Review and customize guardrails in `tools/resilience.py` for your domain
- [ ] Configure cost monitoring and set up budget alerts
- [ ] Review agent instructions in `agents/*.py` and customize for your needs

**Documentation:**
- [ ] Update this README with your specific setup instructions
- [ ] Document any custom tools or agents you've added
- [ ] Create runbooks for common issues and troubleshooting

## Resources

**Google ADK Documentation:**
- [ADK Documentation](https://google.github.io/adk-docs/) - Complete guide to building agents with Google ADK
- [ADK Evaluation Guide](https://google.github.io/adk-docs/evaluate/) - How to create and run evaluations

**API Providers:**
- [OpenRouter](https://openrouter.ai) - Multi-provider model API (recommended for testing)
- [Google AI Studio](https://aistudio.google.com) - Direct Google API access
- [Brave Search API](https://brave.com/search/api/) - Web search API integration

**Observability:**
- [PostHog AI Engineering](https://posthog.com/docs/ai-engineering) - PostHog setup and best practices for AI agents

**Model Recommendations:**
- `gemini-3-flash-preview` - Fast, cost-effective model great for testing and development
- Kimi k2.5 on OpenZen - Excellent alternative option available through OpenRouter
- Both work well with OpenRouter's $5 minimum credit requirement

## Getting Help

If you encounter issues:

1. **Check your `.env` file**: Ensure API keys are correctly set and match the format expected
2. **Verify model names**: OpenRouter models need the `openrouter/` prefix, Google models may need `google/` prefix
3. **Review logs**: Use `adk web .` to see detailed execution traces and identify where failures occur
4. **Test API keys**: Try making a direct API call to verify your keys work
5. **Check PostHog**: If configured, check PostHog for detailed error logs and analytics

## License

MIT License - Feel free to use this as a template for your own production AI agents. Customize it, extend it, and build something great!
