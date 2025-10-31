#!/bin/bash

# Setup script for fine-tuning dependencies
echo "Setting up fine-tuning environment..."

# Install required packages
echo "Installing fine-tuning dependencies..."
pip install transformers datasets peft bitsandbytes accelerate

# Install Hugging Face hub for model download
pip install huggingface-hub

# Create directories if they don't exist
mkdir -p /home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model

echo "Fine-tuning environment setup complete!"
echo ""
echo "Next steps:"
echo "1. Authenticate with Hugging Face (if needed):"
echo "   huggingface-cli login"
echo ""
echo "2. Run the fine-tuning script:"
echo "   cd /home/raai/development/raai-llm/raspberry_pi_voice_assistant"
echo "   python actual_finetune.py"
echo ""
echo "Note: Fine-tuning Qwen2.5-3B requires significant GPU memory."
echo "For systems with limited memory, consider using QLoRA techniques."