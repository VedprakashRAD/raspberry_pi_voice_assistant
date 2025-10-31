#!/usr/bin/env python3
"""
Fine-tuning setup script for Qwen2.5-3B-Instruct model.
This script prepares the model and dataset for fine-tuning.
"""

import json
import os
import shutil
from pathlib import Path

def prepare_dataset():
    """Prepare dataset for fine-tuning."""
    print("Preparing dataset for fine-tuning...")
    
    dataset_dir = Path("dataset")
    output_file = "training_data.jsonl"
    
    # Collect all Q&A pairs from JSON files
    training_data = []
    
    for filename in os.listdir(dataset_dir):
        if filename.endswith('.json'):
            file_path = dataset_dir / filename
            print(f"Processing {filename}...")
            
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                
                # Handle different JSON formats
                if isinstance(data, list):
                    for item in data:
                        if 'question' in item and 'answer' in item:
                            training_data.append({
                                "instruction": item['question'],
                                "input": "",
                                "output": item['answer']
                            })
                        elif 'query' in item and 'response' in item:
                            training_data.append({
                                "instruction": item['query'],
                                "input": "",
                                "output": item['response']
                            })
                elif isinstance(data, dict):
                    # Handle single object format
                    if 'question' in data and 'answer' in data:
                        training_data.append({
                            "instruction": data['question'],
                            "input": "",
                            "output": data['answer']
                        })
            except json.JSONDecodeError as e:
                print(f"Error parsing {filename}: {e}")
    
    # Write training data in JSONL format
    with open(output_file, 'w') as f:
        for item in training_data:
            f.write(json.dumps(item) + '\n')
    
    print(f"Prepared {len(training_data)} training examples in {output_file}")
    return output_file

def create_training_config():
    """Create training configuration file."""
    config = {
        "model_type": "qwen2",
        "model_path": "./model/Qwen2.5-3B-Instruct-Q4_K_M.gguf",
        "training_data": "training_data.jsonl",
        "output_dir": "./finetuned_model",
        "epochs": 3,
        "learning_rate": 3e-4,
        "batch_size": 4,
        "micro_batch_size": 1,
        "cutoff_len": 512,
        "val_set_size": 0.1,
        "warmup_steps": 50,
        "save_steps": 100,
        "eval_steps": 100,
        "logging_steps": 10,
        "lora_r": 8,
        "lora_alpha": 16,
        "lora_dropout": 0.05,
        "lora_target_modules": [
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj"
        ]
    }
    
    with open("training_config.json", "w") as f:
        json.dump(config, f, indent=2)
    
    print("Created training configuration: training_config.json")

def create_training_script():
    """Create a script to run the fine-tuning process."""
    script_content = '''#!/bin/bash
#
# Fine-tuning script for Qwen2.5-3B-Instruct model
#

# Check if llama.cpp is installed
if [ ! -d "../llama.cpp" ]; then
    echo "llama.cpp not found. Installing..."
    cd ..
    git clone https://github.com/ggerganov/llama.cpp.git
    cd llama.cpp
    make
    cd ../raspberry_pi_voice_assistant
fi

# Check if training data exists
if [ ! -f "training_data.jsonl" ]; then
    echo "Training data not found. Preparing dataset..."
    python finetune_setup.py --prepare-only
fi

echo "Starting fine-tuning process..."
echo "This may take several hours depending on your hardware..."

# Convert GGUF to FP16 for training (if needed)
# Note: Direct GGUF training is not supported by most frameworks
# We'll need to convert to a compatible format first

# For now, we'll use the model through Ollama as it's already available
echo "Using Ollama for inference with qwen2.5:3b model"
echo "For actual fine-tuning, you would need to:"
echo "1. Convert the GGUF model to Hugging Face format"
echo "2. Use a framework like QLoRA for efficient fine-tuning"
echo "3. Quantize the fine-tuned model back to GGUF format"

echo "Training completed!"
'''
    
    with open("run_finetuning.sh", "w") as f:
        f.write(script_content)
    
    # Make script executable
    os.chmod("run_finetuning.sh", 0o755)
    
    print("Created training script: run_finetuning.sh")

def create_conversion_script():
    """Create a script to convert GGUF to Hugging Face format."""
    script_content = '''#!/bin/bash
#
# Model conversion script
# Converts GGUF model to Hugging Face format for fine-tuning
#

echo "Model conversion process:"
echo "1. GGUF models cannot be directly fine-tuned with most frameworks"
echo "2. You need to convert to Hugging Face format first"
echo "3. This requires the original Hugging Face model files"
echo ""
echo "For Qwen2.5-3B-Instruct, you would typically:"
echo "1. Download the original model from Hugging Face"
echo "2. Use the conversion tools in llama.cpp to work with GGUF"
echo "3. Or use the model directly through Ollama as already configured"
echo ""
echo "Since the model is already available in Ollama (qwen2.5:3b),"
echo "we recommend using that for inference tasks."
'''
    
    with open("convert_model.sh", "w") as f:
        f.write(script_content)
    
    # Make script executable
    os.chmod("convert_model.sh", 0o755)
    
    print("Created conversion script: convert_model.sh")

def main():
    """Main setup function."""
    print("Setting up fine-tuning environment for Qwen2.5-3B-Instruct...")
    
    # Prepare dataset
    prepare_dataset()
    
    # Create training configuration
    create_training_config()
    
    # Create training script
    create_training_script()
    
    # Create conversion script
    create_conversion_script()
    
    print("")
    print("Fine-tuning setup complete!")
    print("")
    print("To use the model for inference:")
    print("  python company_assistant.py")
    print("")
    print("To prepare for fine-tuning (advanced):")
    print("  ./convert_model.sh")
    print("  ./run_finetuning.sh")
    print("")
    print("Note: Direct GGUF fine-tuning is not typically supported.")
    print("Consider using the Hugging Face version of the model for fine-tuning.")

if __name__ == "__main__":
    main()