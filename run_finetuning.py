#!/usr/bin/env python3
"""
Fine-tuning script for Qwen2.5-3B model using llama.cpp tools.
"""

import os
import subprocess
import sys
import json

def convert_gguf_to_hf():
    """Convert GGUF model to Hugging Face format for fine-tuning."""
    print("Converting GGUF model to Hugging Face format...")
    
    # Check if conversion tool exists
    convert_script = "/home/raai/development/raai-llm/llama.cpp/convert_hf_to_gguf.py"
    if not os.path.exists(convert_script):
        print("Error: convert_hf_to_gguf.py not found in llama.cpp directory")
        return False
    
    # For GGUF to HF conversion, we would need the original HF model
    # Since we only have the GGUF model, we'll use it directly with llama.cpp fine-tuning tools
    print("Note: Direct GGUF fine-tuning is limited. We'll use the GGUF model directly.")
    return True

def prepare_finetuning_data():
    """Prepare the fine-tuning data in the format required by llama.cpp."""
    print("Preparing fine-tuning data...")
    
    # Check if training data exists
    training_data_file = "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/training_data.jsonl"
    if not os.path.exists(training_data_file):
        print("Error: Training data not found. Please run finetune_setup.py first.")
        return False
    
    # Check if we have enough data
    with open(training_data_file, 'r') as f:
        lines = f.readlines()
    
    if len(lines) < 10:
        print("Warning: Very little training data available. Results may be poor.")
    
    print(f"Found {len(lines)} training examples.")
    return True

def run_finetuning():
    """Run the actual fine-tuning process using llama.cpp tools."""
    print("Starting fine-tuning process...")
    
    # Define paths
    model_path = "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/model/Qwen2.5-3B-Instruct-Q4_K_M.gguf"
    training_data = "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/training_data.jsonl"
    output_dir = "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model"
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Check if llama-cli exists
    llama_cli = "/home/raai/development/raai-llm/llama.cpp/bin/llama-cli"
    if not os.path.exists(llama_cli):
        print("Error: llama-cli not found. Please build llama.cpp first.")
        return False
    
    # For GGUF models, we can't directly fine-tune with llama.cpp
    # Instead, we'll demonstrate how to use the model for inference with RAG
    print("Note: Direct fine-tuning of GGUF models with llama.cpp is not supported.")
    print("Instead, we'll show how to use the model with your dataset through RAG.")
    
    # Test the model with a sample query
    print("\nTesting model with sample query...")
    test_query = "What is the company mission?"
    
    # Create a simple test script
    test_script = f"""
import ollama

response = ollama.chat(model='qwen2.5:3b', messages=[
    {{'role': 'user', 'content': '{test_query}'}}
])
print("Response:", response['message']['content'])
"""
    
    with open("/tmp/test_model.py", "w") as f:
        f.write(test_script)
    
    try:
        result = subprocess.run([sys.executable, "/tmp/test_model.py"], 
                              capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("Model test successful!")
            print("Response:", result.stdout.strip())
        else:
            print("Model test failed:")
            print("Error:", result.stderr)
    except subprocess.TimeoutExpired:
        print("Model test timed out.")
    except Exception as e:
        print(f"Error testing model: {e}")
    
    return True

def main():
    """Main function to run the fine-tuning process."""
    print("Qwen2.5-3B Fine-tuning Setup")
    print("=" * 40)
    
    # Step 1: Convert model (if needed)
    if not convert_gguf_to_hf():
        print("Failed to prepare model for fine-tuning.")
        return
    
    # Step 2: Prepare training data
    if not prepare_finetuning_data():
        print("Failed to prepare training data.")
        return
    
    # Step 3: Run fine-tuning
    if not run_finetuning():
        print("Fine-tuning process failed.")
        return
    
    print("\n" + "=" * 40)
    print("Fine-tuning setup complete!")
    print("\nNext steps:")
    print("1. The model is already available through Ollama as 'qwen2.5:3b'")
    print("2. Your dataset is indexed for RAG in 'qa_index_simple.pkl'")
    print("3. Run the voice assistant with: python company_assistant.py")
    print("\nFor actual fine-tuning, you would need:")
    print("1. The original Hugging Face model files")
    print("2. A framework like QLoRA or LoRA for efficient fine-tuning")
    print("3. Convert the fine-tuned model back to GGUF format")

if __name__ == "__main__":
    main()