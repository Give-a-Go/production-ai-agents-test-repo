"""
Mock search tool for the research agent.
Simulates web search without requiring API keys.
"""
from typing import List, Dict
from tools.logging_utils import setup_logger, log_tool_call
from tools.resilience import retry_with_backoff, validate_input

logger = setup_logger(__name__)


@log_tool_call(logger, "researcher")
@retry_with_backoff(retries=3, base_delay=0.5)
@validate_input(max_length=200)
def search_web(query: str, session_id: str = "unknown") -> Dict:
    """
    Search the web for information on a given query.
    
    Args:
        query: The search query string
        session_id: Unique session identifier for logging
        
    Returns:
        Dictionary containing search results with titles and URLs
        
    Example:
        >>> search_web("latest AI developments", session_id="abc123")
        {
            "query": "latest AI developments",
            "results": [
                {"title": "AI Breakthrough 2024", "url": "https://example.com/ai"},
                {"title": "Future of Agents", "url": "https://example.com/agents"},
            ]
        }
    """
    # Mock search results based on query keywords
    query_lower = query.lower()
    
    results = []
    
    if any(word in query_lower for word in ["ai", "artificial intelligence", "agent"]):
        results = [
            {"title": "The Rise of AI Agents in Production", "url": "https://techblog.example.com/ai-agents"},
            {"title": "Building Effective AI Systems", "url": "https://research.example.com/effective-ai"},
            {"title": "Multi-Agent Architectures Explained", "url": "https://docs.example.com/multi-agent"},
        ]
    elif any(word in query_lower for word in ["python", "programming", "code"]):
        results = [
            {"title": "Python Best Practices 2024", "url": "https://python.example.com/best-practices"},
            {"title": "Writing Clean Code", "url": "https://dev.example.com/clean-code"},
            {"title": "Modern Python Patterns", "url": "https://patterns.example.com/python"},
        ]
    elif any(word in query_lower for word in ["climate", "environment", "green"]):
        results = [
            {"title": "Climate Change Updates 2024", "url": "https://env.example.com/climate"},
            {"title": "Sustainable Technology", "url": "https://green.example.com/tech"},
            {"title": "Environmental Impact Report", "url": "https://reports.example.com/environment"},
        ]
    else:
        results = [
            {"title": f"Search Results for: {query}", "url": f"https://search.example.com?q={query}"},
            {"title": "General Knowledge Base", "url": "https://kb.example.com/general"},
            {"title": "Research Database", "url": "https://db.example.com/research"},
        ]
    return {
        "query": query,
        "results": results[:5],  # Limit to 5 results
        "total_found": len(results)
    }
