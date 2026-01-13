#!/usr/bin/env python
"""
Test script to verify LLM configuration.

This script tests that the LLM provider is correctly configured
and can be loaded without errors.

Usage:
    python scripts/test_llm_config.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import get_llm
import os


def test_llm_config():
    """Test LLM configuration and display provider info."""
    print("=" * 60)
    print("NimbusOps LLM Configuration Test")
    print("=" * 60)
    
    # Check environment variables
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    print(f"\nConfigured Provider: {provider}")
    
    if provider == "huggingface":
        model = os.getenv("HUGGINGFACE_MODEL", "meta-llama/Meta-Llama-3-8B-Instruct")
        token = os.getenv("HUGGINGFACE_API_TOKEN", "")
        
        print(f"Model: {model}")
        print(f"Token configured: {'Yes' if token else 'No (required!)'}")
        
        if not token:
            print("\n[ERROR] HUGGINGFACE_API_TOKEN not set!")
            print("Get your free token at: https://huggingface.co/settings/tokens")
            return False
    
    elif provider == "openai":
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        api_key = os.getenv("OPENAI_API_KEY", "")
        
        print(f"Model: {model}")
        print(f"API Key configured: {'Yes' if api_key else 'No (required!)'}")
        
        if not api_key:
            print("\n[ERROR] OPENAI_API_KEY not set!")
            print("Get your API key at: https://platform.openai.com/api-keys")
            return False
    
    # Try to load LLM
    print("\nLoading LLM...")
    try:
        llm = get_llm()
        print(f"[SUCCESS] LLM loaded: {type(llm).__name__}")
        
        # Display LLM details
        if hasattr(llm, 'model'):
            print(f"Model name: {llm.model}")
        if hasattr(llm, 'repo_id'):
            print(f"Repository: {llm.repo_id}")
        if hasattr(llm, 'temperature'):
            print(f"Temperature: {llm.temperature}")
        
        print("\n" + "=" * 60)
        print("Configuration test PASSED!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"[ERROR] Failed to load LLM: {e}")
        print("\nPlease check your .env configuration.")
        return False


if __name__ == "__main__":
    success = test_llm_config()
    sys.exit(0 if success else 1)
