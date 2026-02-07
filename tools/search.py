"""
Mock search tool for the research agent.
Simulates web search without requiring API keys.
Can use Brave Search API if BRAVE_SEARCH_API_KEY is set.
"""
import os
import json
import requests
from typing import List, Dict
from tools.logging_utils import setup_logger, log_tool_call
from tools.resilience import retry_with_backoff, validate_input

logger = setup_logger(__name__)

# #region debug log
with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
    f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"A","location":"search.py:import","message":"Module imported","data":{"has_os":True},"timestamp":int(__import__('time').time()*1000)})+'\n')
# #endregion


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
    # #region debug log
    with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
        f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"A","location":"search.py:search_web:entry","message":"Function called","data":{"query":query,"session_id":session_id},"timestamp":int(__import__('time').time()*1000)})+'\n')
    # #endregion
    
    # Check for Brave Search API key
    brave_api_key = os.getenv("BRAVE_SEARCH_API_KEY")
    
    # #region debug log
    with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
        f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"B","location":"search.py:search_web:env_check","message":"Environment variable check","data":{"brave_api_key_exists":brave_api_key is not None,"brave_api_key_length":len(brave_api_key) if brave_api_key else 0},"timestamp":int(__import__('time').time()*1000)})+'\n')
    # #endregion
    
    # Use Brave Search API if key is available
    if brave_api_key:
        try:
            # #region debug log
            with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
                f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"C","location":"search.py:search_web:brave_api_call","message":"Attempting Brave API call","data":{"query":query},"timestamp":int(__import__('time').time()*1000)})+'\n')
            # #endregion
            
            url = "https://api.search.brave.com/res/v1/web/search"
            headers = {
                "Accept": "application/json",
                "X-Subscription-Token": brave_api_key
            }
            params = {
                "q": query,
                "count": 5
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            # #region debug log
            with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
                f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"C","location":"search.py:search_web:brave_api_response","message":"Brave API response received","data":{"status_code":response.status_code,"has_json":True},"timestamp":int(__import__('time').time()*1000)})+'\n')
            # #endregion
            
            response.raise_for_status()
            data = response.json()
            
            # #region debug log
            with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
                f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"D","location":"search.py:search_web:brave_api_raw","message":"Raw Brave API response structure","data":{"top_level_keys":list(data.keys()) if isinstance(data, dict) else "not_dict","has_web":isinstance(data.get("web"), dict) if isinstance(data, dict) else False},"timestamp":int(__import__('time').time()*1000)})+'\n')
            # #endregion
            
            results = []
            # Try different possible response structures
            web_results = None
            if isinstance(data, dict):
                if "web" in data and isinstance(data["web"], dict):
                    web_results = data["web"].get("results", [])
                elif "results" in data:
                    web_results = data["results"]
                elif "web" in data and isinstance(data["web"], list):
                    web_results = data["web"]
            
            # #region debug log
            with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
                f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"D","location":"search.py:search_web:brave_api_parse","message":"Parsing Brave API results","data":{"web_results_count":len(web_results) if web_results else 0,"web_results_type":type(web_results).__name__ if web_results else "None","first_result_keys":list(web_results[0].keys()) if web_results and len(web_results) > 0 else []},"timestamp":int(__import__('time').time()*1000)})+'\n')
            # #endregion
            
            if web_results:
                for item in web_results:
                    if isinstance(item, dict):
                        results.append({
                            "title": item.get("title", ""),
                            "url": item.get("url", ""),
                            "description": item.get("description", "")
                        })
            
            # #region debug log
            with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
                f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"C","location":"search.py:search_web:brave_api_success","message":"Brave API call successful","data":{"results_count":len(results),"first_result_title":results[0].get("title", "") if results else "","first_result_url":results[0].get("url", "") if results else ""},"timestamp":int(__import__('time').time()*1000)})+'\n')
            # #endregion
            
            if results:
                return_value = {
                    "query": query,
                    "results": results[:5],
                    "total_found": len(results)
                }
                # #region debug log
                with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
                    f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"C","location":"search.py:search_web:brave_api_return","message":"Returning Brave API results","data":{"returning_real_results":True,"results_count":len(return_value["results"]),"first_url":return_value["results"][0].get("url", "") if return_value["results"] else ""},"timestamp":int(__import__('time').time()*1000)})+'\n')
                # #endregion
                return return_value
            else:
                # #region debug log
                with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
                    f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"D","location":"search.py:search_web:brave_api_empty","message":"Brave API returned empty results, falling back to mock","data":{"raw_response_keys":list(data.keys()) if isinstance(data, dict) else "not_dict"},"timestamp":int(__import__('time').time()*1000)})+'\n')
                # #endregion
                logger.warning("Brave Search API returned empty results, falling back to mock")
                # Fall through to mock implementation
        except Exception as e:
            # #region debug log
            with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
                f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"C","location":"search.py:search_web:brave_api_error","message":"Brave API call failed","data":{"error_type":type(e).__name__,"error_message":str(e)},"timestamp":int(__import__('time').time()*1000)})+'\n')
            # #endregion
            logger.warning(f"Brave Search API failed, falling back to mock: {e}")
            # Fall through to mock implementation
    
    # #region debug log
    with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
        f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"A","location":"search.py:search_web:mock_fallback","message":"Using mock implementation","data":{"query":query},"timestamp":int(__import__('time').time()*1000)})+'\n')
    # #endregion
    
    # Mock search results based on query keywords (fallback)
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
    
    # #region debug log
    with open('/Users/sthukral/Documents/GitHub/production-ai-agents-test-repo/.cursor/debug.log', 'a') as f:
        f.write(json.dumps({"sessionId":"debug-session","runId":"initial","hypothesisId":"A","location":"search.py:search_web:return","message":"Returning mock results","data":{"results_count":len(results)},"timestamp":int(__import__('time').time()*1000)})+'\n')
    # #endregion
    
    return {
        "query": query,
        "results": results[:5],  # Limit to 5 results
        "total_found": len(results)
    }
