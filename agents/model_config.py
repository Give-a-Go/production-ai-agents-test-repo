"""
Model configuration helper for OpenRouter and Google API support.
"""
import os
from typing import Union


def get_model() -> Union[object, str]:
    """
    Get the appropriate model configuration based on environment variables.
    
    Priority:
    1. If OPENROUTER_API_KEY is set, use OpenRouter via LiteLlm
    2. Otherwise, fall back to Google API with GOOGLE_API_KEY
    
    Returns:
        LiteLlm instance for OpenRouter, or string model name for direct Google API
    
    Raises:
        ValueError: If neither API key is configured
    """
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    google_api_key = os.getenv("GOOGLE_API_KEY")
    default_model = os.getenv("DEFAULT_MODEL", "gemini-3-flash-preview")
    
    # Use OpenRouter if API key is present
    if openrouter_api_key:
        from google.adk.models.lite_llm import LiteLlm
        
        # Determine model name
        if default_model.startswith("openrouter/"):
            model_name = default_model
        elif default_model.startswith("google/"):
            # Convert google/ prefix to openrouter/google/ format
            model_name = f"openrouter/{default_model}"
        else:
            # Default to Gemini 3 Flash Preview on OpenRouter
            model_name = "openrouter/google/gemini-3-flash-preview"
        
        return LiteLlm(
            model=model_name,
            api_key=openrouter_api_key,
            api_base="https://openrouter.ai/api/v1"
        )
    
    # Fall back to direct Google API
    elif google_api_key:
        # Return model name as string for native Google API support
        # Strip 'google/' prefix if present (not needed for direct Google API)
        if default_model.startswith("google/"):
            return default_model.replace("google/", "", 1)
        return default_model
    
    else:
        raise ValueError(
            "No API key found. Set either OPENROUTER_API_KEY or GOOGLE_API_KEY "
            "in your .env file. Get OpenRouter key at https://openrouter.ai or "
            "Google API key at https://aistudio.google.com"
        )
