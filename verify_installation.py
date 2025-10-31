#!/usr/bin/env python3
"""
Verification script for the Raspberry Pi Voice Assistant installation.
"""

import os
import sys
import subprocess

def check_file_exists(filepath, description):
    """Check if a file exists and report status."""
    if os.path.exists(filepath):
        print(f"✅ {description}: FOUND")
        return True
    else:
        print(f"❌ {description}: NOT FOUND")
        return False

def check_command_exists(command, description):
    """Check if a command exists and report status."""
    try:
        subprocess.run(command, shell=True, check=True, capture_output=True)
        print(f"✅ {description}: AVAILABLE")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"❌ {description}: NOT AVAILABLE")
        return False

def check_python_package(package, description):
    """Check if a Python package is installed."""
    try:
        __import__(package)
        print(f"✅ {description}: INSTALLED")
        return True
    except ImportError:
        print(f"❌ {description}: NOT INSTALLED")
        return False

def main():
    """Main verification function."""
    print("Raspberry Pi Voice Assistant - Installation Verification")
    print("=" * 60)
    
    # Check core files
    print("\n📁 File Verification:")
    files_to_check = [
        ("/home/raai/development/raai-llm/raspberry_pi_voice_assistant/model/Qwen2.5-3B-Instruct-Q4_K_M.gguf", "GGUF Model File"),
        ("/home/raai/development/raai-llm/raspberry_pi_voice_assistant/training_data.jsonl", "Training Data"),
        ("/home/raai/development/raai-llm/raspberry_pi_voice_assistant/qa_index_simple.pkl", "RAG Index"),
        ("/home/raai/development/raai-llm/raspberry_pi_voice_assistant/company_assistant.py", "Main Assistant"),
        ("/home/raai/development/raai-llm/raspberry_pi_voice_assistant/dataset/READYASSIST_QA.json", "Company Dataset"),
    ]
    
    all_files_found = True
    for filepath, description in files_to_check:
        if not check_file_exists(filepath, description):
            all_files_found = False
    
    # Check commands
    print("\n⚙️  Command Verification:")
    commands_to_check = [
        ("which ollama", "Ollama"),
        ("which arecord", "Audio Recording (arecord)"),
        ("which espeak-ng", "Text-to-Speech (espeak-ng)"),
    ]
    
    all_commands_available = True
    for command, description in commands_to_check:
        if not check_command_exists(command, description):
            all_commands_available = False
    
    # Check Python packages
    print("\n🐍 Python Package Verification:")
    packages_to_check = [
        ("ollama", "Ollama Python Client"),
        ("faster_whisper", "Faster Whisper"),
        # ("sentence_transformers", "Sentence Transformers"),  # Not critical for basic functionality
        ("pickle", "Pickle (built-in)"),
    ]
    
    all_packages_installed = True
    for package, description in packages_to_check:
        if not check_python_package(package, description):
            all_packages_installed = False
    
    # Check Ollama model
    print("\n🤖 Model Verification:")
    try:
        import ollama
        models = ollama.list()
        qwen_available = any("qwen2.5:3b" in model['name'] for model in models['models'])
        if qwen_available:
            print("✅ Qwen2.5:3b Model: AVAILABLE")
        else:
            print("❌ Qwen2.5:3b Model: NOT AVAILABLE")
    except Exception as e:
        print(f"❌ Qwen2.5:3b Model: ERROR - {e}")
        qwen_available = False
    
    # Summary
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY:")
    print("=" * 60)
    
    if all_files_found:
        print("✅ All required files are present")
    else:
        print("❌ Some required files are missing")
    
    if all_commands_available:
        print("✅ All required commands are available")
    else:
        print("❌ Some required commands are missing")
    
    if all_packages_installed:
        print("✅ All required Python packages are installed")
    else:
        print("❌ Some required Python packages are missing")
    
    if qwen_available:
        print("✅ Qwen2.5:3b model is available in Ollama")
    else:
        print("❌ Qwen2.5:3b model is not available in Ollama")
    
    # Overall status
    if all_files_found and all_commands_available and all_packages_installed and qwen_available:
        print("\n🎉 INSTALLATION VERIFICATION: PASSED")
        print("   The voice assistant is ready to use!")
        print("\nTo run the voice assistant:")
        print("  cd /home/raai/development/raai-llm/raspberry_pi_voice_assistant")
        print("  python company_assistant.py")
    else:
        print("\n⚠️  INSTALLATION VERIFICATION: FAILED")
        print("   Some components need to be installed or configured.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())