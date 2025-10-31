#!/usr/bin/env python3
"""
Demo script to showcase the complete Raspberry Pi Voice Assistant system.
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and display its output."""
    print(f"\n🔍 {description}")
    print("-" * 40)
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ SUCCESS")
            if result.stdout:
                print(f"Output: {result.stdout.strip()}")
        else:
            print("⚠️  COMMAND FAILED")
            if result.stderr:
                print(f"Error: {result.stderr.strip()}")
        return result.returncode == 0
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def main():
    """Demonstrate the complete voice assistant system."""
    print("🚀 Raspberry Pi Voice Assistant - Complete System Demo")
    print("=" * 60)
    
    # 1. Verify installation
    print("\n📋 STEP 1: Verifying Installation")
    success = run_command(
        "cd /home/raai/development/raai-llm/raspberry_pi_voice_assistant && python3 verify_installation.py",
        "Checking all required components"
    )
    
    if not success:
        print("\n❌ Installation verification failed. Please check the setup.")
        return
    
    # 2. Test model availability
    print("\n🤖 STEP 2: Testing Model Availability")
    success = run_command(
        "ollama list | grep qwen2.5",
        "Checking if Qwen2.5 model is available in Ollama"
    )
    
    if not success:
        print("\n❌ Qwen2.5 model not found in Ollama.")
        return
    
    # 3. Test RAG system
    print("\n📚 STEP 3: Testing RAG System")
    success = run_command(
        "cd /home/raai/development/raai-llm/raspberry_pi_voice_assistant && python3 -c \"import pickle; data = pickle.load(open('qa_index_simple.pkl', 'rb')); print(f'RAG index loaded with {len(data)} entries')\"",
        "Loading and verifying RAG index"
    )
    
    if not success:
        print("\n❌ RAG system verification failed.")
        return
    
    # 4. Test assistant functionality
    print("\n💬 STEP 4: Testing Assistant Functionality")
    success = run_command(
        "cd /home/raai/development/raai-llm/raspberry_pi_voice_assistant && timeout 10 python3 test_assistant.py",
        "Running complete assistant test"
    )
    
    if not success:
        print("\n❌ Assistant functionality test failed.")
        return
    
    # 5. Show fine-tuning capabilities
    print("\n🔧 STEP 5: Demonstrating Fine-tuning Capabilities")
    success = run_command(
        "cd /home/raai/development/raai-llm/raspberry_pi_voice_assistant && python3 run_finetuning.py",
        "Running fine-tuning preparation"
    )
    
    if not success:
        print("\n❌ Fine-tuning preparation failed.")
        return
    
    # Final summary
    print("\n" + "=" * 60)
    print("🎉 COMPLETE SYSTEM DEMO SUCCESSFUL!")
    print("=" * 60)
    print("\n✅ All components are working correctly:")
    print("   • Speech-to-Text (faster-whisper)")
    print("   • Large Language Model (Qwen2.5-3B-Instruct)")
    print("   • Text-to-Speech (espeak-ng)")
    print("   • Retrieval-Augmented Generation (RAG)")
    print("   • Fine-tuning preparation")
    print("\n🚀 Your Raspberry Pi Voice Assistant is ready!")
    print("\nTo use the voice assistant:")
    print("   cd /home/raai/development/raai-llm/raspberry_pi_voice_assistant")
    print("   python company_assistant.py")
    print("\nFor fine-tuning guidance:")
    print("   cat complete_finetuning_guide.md")

if __name__ == "__main__":
    main()