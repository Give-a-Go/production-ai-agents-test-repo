"""
Coordinator agent - routes research tasks to appropriate sub-agents.
"""
from google.adk.agents import Agent
from agents.researcher import researcher_agent
from agents.synthesizer import synthesizer_agent
from agents.model_config import get_model


COORDINATOR_INSTRUCTION = """You are a research coordinator. Your job is to:

1. Understand the user's research query
2. Delegate to the researcher agent to gather information
3. Have the synthesizer agent create a final summary with citations
4. Return the final answer to the user

Workflow:
- User asks a question
→ Send to researcher to gather sources and content
→ Send findings to synthesizer for summary
→ Return formatted answer with citations

Be helpful and direct. If the query is unclear, ask for clarification.
"""


coordinator_agent = Agent(
    model=get_model(),
    name="coordinator",
    description="Coordinates research workflow between searcher and synthesizer",
    instruction=COORDINATOR_INSTRUCTION,
    sub_agents=[researcher_agent, synthesizer_agent],
)
