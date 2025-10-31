#!/usr/bin/env python3
"""
Simple test script for the Raspberry Pi Voice Assistant.
"""

import sys
import os
sys.path.append('/home/raai/development/raai-llm/raspberry_pi_voice_assistant')

from company_assistant import initialize_models, get_rag_context, query_ollama_model

def test_assistant():
    """Test the assistant with a sample query."""
    print("Testing Raspberry Pi Voice Assistant")
    print("=" * 40)
    
    # Initialize models
    print("Initializing models...")
    initialize_models()
    
    # Test query
    query = "What is the company mission?"
    print(f"\nQuery: {query}")
    
    # Get context from RAG
    print("Retrieving context from company dataset...")
    context = get_rag_context(query)
    print(f"Retrieved context: {context[:100]}..." if len(context) > 100 else f"Retrieved context: {context}")
    
    # Prepare prompt
    SYSTEM_PROMPT = "You are a helpful assistant for a company. Answer questions based on the provided context."
    prompt = f"{SYSTEM_PROMPT}\n\nContext: {context}\n\nQuestion: {query}\n\nAnswer concisely:"
    
    # Get response from model
    print("\nGetting response from Qwen model...")
    response = query_ollama_model(prompt)
    print(f"Response: {response}")

if __name__ == "__main__":
    test_assistant()