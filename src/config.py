"""Configuration and LLM setup for NimbusOps agent."""

import os
from functools import lru_cache
from typing import Union

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint

# Load environment variables
load_dotenv()


@lru_cache(maxsize=1)
def get_llm() -> Union[ChatOpenAI, ChatHuggingFace]:
    """
    Get the configured LLM instance.
    
    Supports both OpenAI and HuggingFace models based on LLM_PROVIDER env var.
    Uses caching to ensure a single instance is reused across the application.
    
    Returns:
        Configured LLM instance (ChatOpenAI or ChatHuggingFace)
    """
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    
    if provider == "huggingface":
        model = os.getenv("HUGGINGFACE_MODEL", "meta-llama/Meta-Llama-3-8B-Instruct")
        
        # Create the base endpoint
        llm = HuggingFaceEndpoint(
            repo_id=model,
            temperature=0.1,
            max_new_tokens=512,
            huggingfacehub_api_token=os.getenv("HUGGINGFACE_API_TOKEN"),
            task="conversational",  # Use conversational task for chat models
        )
        
        # Wrap in ChatHuggingFace for chat interface
        return ChatHuggingFace(llm=llm)
    else:
        # Default to OpenAI
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        
        return ChatOpenAI(
            model=model,
            temperature=0,  # Deterministic for consistent triage
        )


def get_langsmith_config() -> dict:
    """
    Get LangSmith configuration for tracing.
    
    Returns:
        Dict with LangSmith project and tracing settings
    """
    return {
        "project_name": os.getenv("LANGSMITH_PROJECT", "nimbusops-agent"),
        "tracing_enabled": os.getenv("LANGSMITH_TRACING", "true").lower() == "true",
    }
