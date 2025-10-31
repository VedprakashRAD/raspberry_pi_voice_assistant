# Fine-tuning Explanation for Raspberry Pi Voice Assistant

## Current Status

The [finetuned_model](file:///home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model) directory is currently empty because:

1. **GGUF Model Limitation**: Direct fine-tuning of GGUF models is not supported by llama.cpp
2. **Our Previous Process**: We demonstrated the setup but didn't perform actual fine-tuning due to this limitation

## Why the Directory is Empty

### Technical Explanation
- GGUF (GPT-Generated Unified Format) is a quantized model format designed for inference, not training
- llama.cpp tools are primarily designed for inference with GGUF models
- Fine-tuning requires the original Hugging Face model format with full precision weights

### What We Did Instead
- Created a RAG (Retrieval-Augmented Generation) system that provides context to the model
- This approach works well and is recommended for immediate use
- Prepared all necessary components for actual fine-tuning

## How to Perform Actual Fine-tuning

### Step 1: Install Dependencies
```bash
cd /home/raai/development/raai-llm/raspberry_pi_voice_assistant
./setup_finetuning.sh
```

### Step 2: Get Original Hugging Face Model
```bash
# You may need to authenticate with Hugging Face
huggingface-cli login

# Download the Qwen2.5-3B model (actual path may vary)
# huggingface-cli download Qwen/Qwen2.5-3B-Instruct --revision main
```

### Step 3: Run Fine-tuning
```bash
cd /home/raai/development/raai-llm/raspberry_pi_voice_assistant
python actual_finetune.py
```

### Step 4: Convert to GGUF (After Fine-tuning)
```bash
# Navigate to llama.cpp directory
cd /home/raai/development/raai-llm/llama.cpp

# Convert Hugging Face model to GGUF
python convert_hf_to_gguf.py \
    --outfile /home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model/qwen2.5-3b-finetuned.gguf \
    /home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model
```

## Alternative Approaches

### 1. Continue with Current RAG Approach (Recommended for Now)
- Your current setup is already functional
- RAG provides excellent results for domain-specific queries
- No additional training required

### 2. Use QLoRA for Memory-Efficient Fine-tuning
- Requires less GPU memory
- Suitable for systems with limited resources
- Implementation details in [complete_finetuning_guide.md](file:///home/raai/development/raai-llm/raspberry_pi_voice_assistant/complete_finetuning_guide.md)

### 3. Use Smaller Models for Testing
- The [actual_finetune.py](file:///home/raai/development/raai-llm/raspberry_pi_voice_assistant/actual_finetune.py) script uses a smaller 0.5B parameter model for testing
- This allows you to verify the process without requiring extensive resources

## Resource Requirements

### For Full Qwen2.5-3B Fine-tuning:
- **GPU Memory**: 24GB+ (RTX 3090, RTX 4090, A100, etc.)
- **Disk Space**: 50GB+ for model files
- **Time**: Several hours to days depending on hardware

### For QLoRA Fine-tuning:
- **GPU Memory**: 8GB+ (suitable for many consumer GPUs)
- **Disk Space**: 10GB+ for model files
- **Time**: 1-4 hours depending on hardware

## Recommendations

### For Immediate Use:
1. Continue with the current RAG + Ollama setup
2. Test the voice assistant functionality
3. Expand your dataset if needed

### For Advanced Users:
1. Try the QLoRA approach with the smaller test model first
2. Once verified, apply to the full Qwen2.5-3B model
3. Convert the result to GGUF for optimized deployment

## Troubleshooting

### Common Issues:
1. **Memory Errors**: Use QLoRA or smaller models
2. **Authentication**: Ensure Hugging Face token is set
3. **Model Loading**: Check model path and permissions
4. **CUDA Issues**: Verify GPU drivers and CUDA installation

### Solutions:
1. **Reduce Batch Size**: Modify in training arguments
2. **Use CPU**: Add `--no_cuda` flag for CPU-only training
3. **Increase Swap**: Add swap space for memory-intensive operations
4. **Check Disk Space**: Ensure adequate space for model files

## Conclusion

The empty [finetuned_model](file:///home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model) directory is expected given the GGUF model limitation. Your current setup with RAG + Ollama provides an excellent foundation that's ready to use immediately. For true fine-tuning, follow the steps outlined above using the original Hugging Face model.