#!/usr/bin/env python3
"""
Script to demonstrate using a fine-tuned model with the voice assistant.
"""

import os
import ollama
import subprocess
import sys

def test_finetuned_model():
    """Test the fine-tuned model if available."""
    print("Testing fine-tuned model...")
    
    # Check if we have a fine-tuned model in Ollama
    try:
        # List available models
        models = ollama.list()
        model_names = [model['name'] for model in models['models']]
        
        # Look for fine-tuned models
        finetuned_models = [name for name in model_names if 'finetuned' in name.lower()]
        
        if finetuned_models:
            print(f"Found fine-tuned models: {finetuned_models}")
            model_name = finetuned_models[0]
        else:
            print("No fine-tuned model found in Ollama. Using qwen2.5:3b.")
            model_name = "qwen2.5:3b"
        
        # Test with a company-specific question
        test_questions = [
            "What is the company mission?",
            "How do I submit an expense report?",
            "What is the fuel delivery policy?",
        ]
        
        for question in test_questions:
            print(f"\nQuestion: {question}")
            
            response = ollama.chat(model=model_name, messages=[
                {'role': 'user', 'content': question}
            ])
            
            print(f"Response: {response['message']['content'][:200]}...")
            
    except Exception as e:
        print(f"Error testing model: {e}")

def demonstrate_rag_enhancement():
    """Demonstrate how RAG enhances the model with company data."""
    print("\n" + "="*50)
    print("RAG Enhancement Demonstration")
    print("="*50)
    
    # Load the simple RAG index
    try:
        import pickle
        
        index_path = "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/qa_index_simple.pkl"
        if os.path.exists(index_path):
            with open(index_path, 'rb') as f:
                index_data = pickle.load(f)
            
            print(f"Loaded {len(index_data['questions'])} Q&A pairs from dataset.")
            
            # Show sample questions
            print("\nSample questions from dataset:")
            for i in range(min(5, len(index_data['questions']))):
                print(f"  {i+1}. {index_data['questions'][i]}")
        else:
            print("RAG index not found.")
            
    except Exception as e:
        print(f"Error loading RAG index: {e}")

def show_voice_assistant_integration():
    """Show how the fine-tuned model integrates with the voice assistant."""
    print("\n" + "="*50)
    print("Voice Assistant Integration")
    print("="*50)
    
    print("""
The voice assistant integrates the model as follows:

1. Speech-to-Text (STT):
   - Uses faster-whisper for accurate transcription
   - Converts spoken queries to text

2. Query Processing:
   - Retrieves relevant context from company dataset (RAG)
   - Formats prompt with context for the model

3. Language Model:
   - Processes query with contextual information
   - Generates appropriate response

4. Text-to-Speech (TTS):
   - Converts response to spoken audio
   - Uses espeak-ng for natural sounding voice

To run the voice assistant:
  python company_assistant.py
""")

def main():
    """Main function to demonstrate model usage."""
    print("Qwen2.5-3B Model Usage Demonstration")
    print("="*40)
    
    # Test the model
    test_finetuned_model()
    
    # Demonstrate RAG enhancement
    demonstrate_rag_enhancement()
    
    # Show voice assistant integration
    show_voice_assistant_integration()
    
    print("\n" + "="*40)
    print("Demonstration complete!")
    print("\nTo run the full voice assistant:")
    print("  python company_assistant.py")

if __name__ == "__main__":
    main()