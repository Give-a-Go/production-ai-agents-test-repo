"""
Researcher agent - performs web searches and fetches content.
"""
from google.adk.agents import Agent
from tools import search_web, fetch_url
from agents.model_config import get_model


RESEARCHER_INSTRUCTION = """You are a research specialist. Your job is to:

1. Search the web for information on the user's query
2. Fetch content from the most relevant URLs found
3. Extract and organize the key information
4. Pass findings to the synthesizer for final summary

Always verify information from multiple sources when possible.
Be thorough but efficient - aim for 2-3 high-quality sources.

Tools available:
- search_web: Search for information on a topic
- fetch_url: Retrieve content from a specific URL
"""


researcher_agent = Agent(
    model=get_model(),
    name="researcher",
    description="Searches the web and fetches content for research tasks",
    instruction=RESEARCHER_INSTRUCTION,
    tools=[search_web, fetch_url],
)
