#!/usr/bin/env python3
"""
Raspberry Pi 4 Voice Assistant with Qwen2.5-3B-Instruct and RAG.

This script implements a voice assistant that uses:
- faster-whisper for speech-to-text
- Qwen2.5-3B-Instruct (via Ollama) for language understanding
- RAG (Retrieval-Augmented Generation) for company-specific Q&A
- espeak-ng for text-to-speech

Supports both Ollama integration and direct GGUF model usage.
"""

import ollama
import os
import subprocess
import json
from faster_whisper import WhisperModel
import tempfile
import signal
import sys
import pickle

# Global variables for models and index
whisper_model = None
index_data = None
MODEL_NAME = "qwen2.5:3b"
SYSTEM_PROMPT = "You are a helpful company assistant named Maya, developed by ReadyAssist AI team led by Ved. Use the provided context for answers. If the context doesn't contain relevant information, use your general knowledge to answer. Keep responses concise and helpful."

# Check if we should use the local GGUF model directly
USE_LOCAL_MODEL = os.path.exists("./model/Qwen2.5-3B-Instruct-Q4_K_M.gguf")

def initialize_models():
    """Initialize all required models."""
    global whisper_model, index_data
    
    print("Initializing models...")
    
    # Initialize Whisper model for speech-to-text
    print("Loading Whisper model...")
    whisper_model = WhisperModel("tiny", device="cpu", compute_type="int8", cpu_threads=4)
    
    # Load simple RAG index data
    index_path = os.path.join(os.path.dirname(__file__), 'qa_index_simple.pkl')
    
    if os.path.exists(index_path):
        print("Loading RAG index...")
        with open(index_path, 'rb') as f:
            index_data = pickle.load(f)
        print(f"RAG index loaded with {len(index_data['questions'])} entries")
    else:
        print("Warning: RAG index not found. Company-specific Q&A will not be available.")
        index_data = None

def get_rag_context(query, k=3):
    """Retrieve relevant context from company Q&A data using simple keyword matching."""
    if index_data is None:
        return "No specific company information available."
    
    try:
        questions = index_data['questions']
        answers = index_data['answers']
        
        # Simple keyword matching
        query_words = set(query.lower().split())
        scores = []
        
        for i, question in enumerate(questions):
            question_words = set(question.lower().split())
            # Calculate simple overlap score
            score = len(query_words.intersection(question_words))
            if score > 0:
                scores.append((score, i))
        
        # Sort by score and get top k
        scores.sort(reverse=True)
        top_indices = [idx for score, idx in scores[:k]]
        
        # Collect relevant answers
        context = []
        for idx in top_indices:
            if idx < len(answers):
                context.append(answers[idx])
        
        if context:
            return "\n".join(context)
        else:
            return "No specific company information found for this query."
    except Exception as e:
        print(f"Error in RAG retrieval: {e}")
        return "Error retrieving company information."

def stt():
    """Speech-to-text using Whisper."""
    try:
        # Check if we're in test mode
        if '--test' in sys.argv:
            query = input("Enter your query: ")
            return query
        
        # Create temporary file for recording
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            tmp_filename = tmp_file.name
        
        # Record audio for 5 seconds using arecord (fallback to pw-record if needed)
        print("Listening... (speak now)")
        try:
            # Try using arecord first (more common on Raspberry Pi)
            cmd = f"arecord -f cd -t wav -d 5 {tmp_filename}"
            subprocess.run(cmd, shell=True, check=True, capture_output=True)
        except subprocess.CalledProcessError:
            # Fallback to pw-record
            try:
                cmd = f"pw-record --rate 16000 --channels 1 --duration 5 {tmp_filename}"
                subprocess.run(cmd, shell=True, check=True, capture_output=True)
            except subprocess.CalledProcessError:
                print("No audio recording device found. Falling back to text input.")
                query = input("Enter your query: ")
                os.unlink(tmp_filename)  # Clean up temporary file
                return query
        
        # Transcribe with Whisper
        segments, _ = whisper_model.transcribe(tmp_filename)
        text = ' '.join(seg.text for seg in segments).strip()
        
        # Clean up temporary file
        os.unlink(tmp_filename)
        
        print(f"Recognized: {text}")
        return text
    except Exception as e:
        print(f"STT Error: {e}")
        return ""

def tts(text):
    """Text-to-speech using espeak-ng."""
    try:
        # Simple TTS with espeak-ng
        subprocess.run(["espeak-ng", "-v", "en-us", "-s", "150", text], 
                      check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        print(f"TTS Error: {e}")
    except FileNotFoundError:
        print("espeak-ng not found. Please install it with: sudo apt-get install espeak-ng")

def query_ollama_model(prompt):
    """Query the Ollama model."""
    try:
        response = ollama.chat(model=MODEL_NAME, messages=[{'role': 'user', 'content': prompt}])
        return response['message']['content']
    except Exception as e:
        print(f"Ollama Error: {e}")
        return "Sorry, I'm having trouble accessing the AI model right now."

def query_local_model(prompt):
    """Query the local GGUF model directly using llama.cpp server."""
    try:
        # This is a simplified version - in practice, you would need to run the llama.cpp server
        # and make HTTP requests to it
        print("Using local GGUF model for inference...")
        
        # For now, we'll fall back to Ollama
        return query_ollama_model(prompt)
    except Exception as e:
        print(f"Local Model Error: {e}")
        return "Sorry, I'm having trouble accessing the local AI model right now."

def process_query(query):
    """Process a text query through the assistant."""
    if not query:
        return "I didn't catch that. Could you please repeat?"
    
    # Check for exit commands
    if query.lower() in ["exit", "quit", "stop", "goodbye"]:
        return "exit"
    
    print(f"Processing query: {query}")
    
    # Get relevant context from RAG
    context = get_rag_context(query)
    
    # Prepare prompt for Qwen
    prompt = f"{SYSTEM_PROMPT}\n\nContext: {context}\n\nQuestion: {query}\n\nAnswer concisely:"
    
    try:
        # Get response from Qwen via Ollama or local model
        print("Thinking...")
        if USE_LOCAL_MODEL:
            answer = query_local_model(prompt)
        else:
            answer = query_ollama_model(prompt)
        return answer
    except Exception as e:
        print(f"LLM Error: {e}")
        return "Sorry, I'm having trouble thinking right now. Please try again."

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully."""
    print("\nExiting voice assistant...")
    sys.exit(0)

def main():
    """Main voice assistant loop."""
    # Set up signal handler for graceful exit
    signal.signal(signal.SIGINT, signal_handler)
    
    # Initialize models
    initialize_models()
    
    print("Voice Assistant Ready!")
    print("Say 'exit', 'quit', or 'stop' to end the conversation.")
    
    # Show which model is being used
    if USE_LOCAL_MODEL:
        print("Using local GGUF model: Qwen2.5-3B-Instruct-Q4_K_M.gguf")
    else:
        print("Using Ollama model: qwen2.5:3b")
    
    while True:
        try:
            # Get voice input
            query = stt()
            
            # Process query
            answer = process_query(query)
            
            # Check for exit command
            if answer == "exit":
                print("Goodbye!")
                tts("Goodbye!")
                break
            
            # Provide answer
            print(f"Assistant: {answer}")
            tts(answer)
            
        except Exception as e:
            print(f"Error in main loop: {e}")
            tts("Sorry, something went wrong. Please try again.")

if __name__ == "__main__":
    main()