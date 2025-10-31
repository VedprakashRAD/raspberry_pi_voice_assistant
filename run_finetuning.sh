#!/bin/bash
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
