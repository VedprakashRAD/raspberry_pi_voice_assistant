#!/usr/bin/env python3
"""
Test script to verify fine-tuning setup
"""

import os

def check_finetuning_setup():
    """Check if fine-tuning setup is complete."""
    print("Checking Fine-tuning Setup")
    print("=" * 30)
    
    # Check if required files exist
    required_files = [
        "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/actual_finetune.py",
        "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/setup_finetuning.sh",
        "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/FINETUNING_EXPLANATION.md"
    ]
    
    all_files_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {os.path.basename(file_path)}: FOUND")
        else:
            print(f"❌ {os.path.basename(file_path)}: NOT FOUND")
            all_files_exist = False
    
    # Check finetuned_model directory
    finetuned_dir = "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model"
    if os.path.exists(finetuned_dir):
        # Check if directory is empty
        if not os.listdir(finetuned_dir):
            print(f"⚠️  {os.path.basename(finetuned_dir)}: EMPTY (Expected - GGUF models cannot be directly fine-tuned)")
        else:
            print(f"✅ {os.path.basename(finetuned_dir)}: CONTAINS FILES")
    else:
        print(f"❌ {os.path.basename(finetuned_dir)}: NOT FOUND")
        all_files_exist = False
    
    print("\n" + "=" * 30)
    if all_files_exist:
        print("✅ Fine-tuning setup verification: PASSED")
        print("\nNext steps:")
        print("1. Run setup_finetuning.sh to install dependencies")
        print("2. Review FINETUNING_EXPLANATION.md for detailed instructions")
        print("3. For actual fine-tuning, you'll need the original Hugging Face model")
    else:
        print("❌ Fine-tuning setup verification: FAILED")
        print("Some required files are missing.")

if __name__ == "__main__":
    check_finetuning_setup()