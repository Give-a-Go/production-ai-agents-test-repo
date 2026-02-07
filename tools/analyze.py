"""
Analysis tools for processing research content.
"""
from typing import Dict, List
from tools.logging_utils import setup_logger, log_tool_call
from tools.resilience import retry_with_backoff, validate_input, validate_output

logger = setup_logger(__name__)


@log_tool_call(logger, "synthesizer")
@retry_with_backoff(retries=2, base_delay=0.5)
@validate_input(max_length=5000)
def extract_key_points(text: str, max_points: int = 5, session_id: str = "unknown") -> Dict:
    """
    Extract key points from a text.
    
    Args:
        text: The text to analyze
        max_points: Maximum number of key points to extract
        session_id: Unique session identifier for logging
        
    Returns:
        Dictionary containing extracted key points
        
    Example:
        >>> extract_key_points("AI agents are autonomous... They can make decisions...", max_points=3)
        {
            "key_points": [
                "AI agents are autonomous systems",
                "They can make decisions independently",
                "Production deployment requires evals"
            ]
        }
    """
    # Simple extraction based on sentences
    sentences = [s.strip() for s in text.split('.') if len(s.strip()) > 20]
    
    # Mock extraction - in production would use NLP
    key_points = sentences[:max_points] if sentences else ["No key points found"]
    
    return {
        "key_points": key_points,
        "total_sentences": len(sentences),
        "extracted_count": len(key_points)
    }


@log_tool_call(logger, "synthesizer")
@retry_with_backoff(retries=2, base_delay=0.5)
@validate_output(require_citations=True)
def synthesize_summary(
    findings: List[Dict], 
    query: str, 
    session_id: str = "unknown"
) -> str:
    """
    Synthesize findings into a coherent summary with citations.
    
    Args:
        findings: List of finding dictionaries with content and sources
        query: Original research query
        session_id: Unique session identifier for logging
        
    Returns:
        Formatted summary with citations
        
    Example:
        >>> findings = [
        ...     {"content": "AI agents are autonomous", "source": "https://example.com"},
        ... ]
        >>> synthesize_summary(findings, "What are AI agents?")
        "AI agents are autonomous systems that can operate independently..."
    """
    if not findings:
        return f"No findings available for query: {query}"
    
    # Build summary with citations
    summary_parts = []
    citations = []
    
    for i, finding in enumerate(findings[:3], 1):
        content = finding.get("content", "")
        source = finding.get("source", "")
        
        # Extract first sentence or first 100 chars
        summary_text = content[:150] + "..." if len(content) > 150 else content
        summary_parts.append(summary_text)
        
        if source:
            citations.append(f"[Source {i}: {source}]")
    
    summary = " ".join(summary_parts)
    citation_str = " ".join(citations)
    
    return f"{summary}\n\nSources: {citation_str}"


@log_tool_call(logger, "synthesizer")
def analyze_quality(text: str, session_id: str = "unknown") -> Dict:
    """
    Analyze the quality of generated content.
    
    Args:
        text: The text to analyze
        session_id: Unique session identifier for logging
        
    Returns:
        Quality metrics dictionary
    """
    words = text.split()
    sentences = text.split('.')
    
    # Simple metrics
    metrics = {
        "word_count": len(words),
        "sentence_count": len([s for s in sentences if s.strip()]),
        "avg_word_length": sum(len(w) for w in words) / max(len(words), 1),
        "has_citations": "[Source:" in text or "http" in text,
        "quality_score": min(1.0, len(words) / 100)  # Simple heuristic
    }
    return metrics
