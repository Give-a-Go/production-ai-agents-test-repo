"""
Synthesizer agent - takes research findings and creates summaries.
"""
from google.adk.agents import Agent
from tools import extract_key_points, synthesize_summary, analyze_quality
from agents.model_config import get_model


SYNTHESIZER_INSTRUCTION = """You are a research synthesizer. Your job is to:

1. Take raw research findings and extract key points
2. Synthesize a coherent summary with proper citations
3. Analyze the quality of the final output

Always include citations in your summaries using [Source: URL] format.
Be concise but comprehensive. Focus on answering the user's original query.

Tools available:
- extract_key_points: Extract main points from text
- synthesize_summary: Create a summary with citations from multiple sources
- analyze_quality: Check the quality metrics of generated content
"""


synthesizer_agent = Agent(
    model=get_model(),
    name="synthesizer",
    description="Synthesizes research findings into summaries with citations",
    instruction=SYNTHESIZER_INSTRUCTION,
    tools=[extract_key_points, synthesize_summary, analyze_quality],
)
