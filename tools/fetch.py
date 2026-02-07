"""
Mock fetch tool for retrieving web content.
Simulates fetching and parsing web pages.
"""
from typing import Dict
from tools.logging_utils import setup_logger, log_tool_call
from tools.resilience import retry_with_backoff, validate_input

logger = setup_logger(__name__)


@log_tool_call(logger, "researcher")
@retry_with_backoff(retries=3, base_delay=0.5)
@validate_input(max_length=500)
def fetch_url(url: str, session_id: str = "unknown") -> Dict:
    """
    Fetch and parse content from a URL.
    
    Args:
        url: The URL to fetch
        session_id: Unique session identifier for logging
        
    Returns:
        Dictionary containing fetched content and metadata
        
    Example:
        >>> fetch_url("https://example.com/article", session_id="abc123")
        {
            "url": "https://example.com/article",
            "title": "Article Title",
            "content": "Article content...",
            "word_count": 250
        }
    """
    # Mock content based on URL patterns
    url_lower = url.lower()
    
    if "ai" in url_lower or "agent" in url_lower:
        content = """
        AI agents are transforming how we build software. These autonomous systems can 
        perceive their environment, make decisions, and take actions to achieve specific goals.
        Key characteristics include autonomy, reactivity, proactivity, and social ability.
        Production deployment requires careful consideration of evals, observability, and error handling.
        """
        title = "Understanding AI Agents"
    elif "python" in url_lower or "code" in url_lower:
        content = """
        Python remains the language of choice for AI development. Key best practices include
        using type hints, writing comprehensive tests, following PEP 8, and leveraging virtual
        environments. Modern Python supports async/await patterns for concurrent operations.
        """
        title = "Python Development Guide"
    elif "climate" in url_lower or "env" in url_lower:
        content = """
        Climate change continues to be a pressing global issue. Recent developments include
        advances in renewable energy, carbon capture technology, and sustainable agriculture.
        Technology plays a crucial role in monitoring and mitigating environmental impact.
        """
        title = "Environmental Research"
    else:
        content = f"""
        Content from {url}. This is a mock representation of web content that would
        be fetched in a production environment. The actual implementation would use
        libraries like requests and BeautifulSoup to parse real HTML content.
        """
        title = "General Web Content"
    
    words = content.split()
    
    return {
        "url": url,
        "title": title,
        "content": content.strip(),
        "word_count": len(words),
        "fetch_success": True
    }
