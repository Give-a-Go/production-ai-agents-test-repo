"""
Root agent entry point for ADK.
This is the main entry point that ADK will load.
"""
from google.adk.apps import App
from agents import coordinator_agent

# Create an App with a valid name (letters, digits, underscores only)
# ADK requires app names to be valid identifiers
app = App(
    name="production_ai_agents_test_repo",
    root_agent=coordinator_agent,
)
