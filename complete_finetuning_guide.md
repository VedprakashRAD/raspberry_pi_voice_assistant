# Complete Fine-tuning Guide for Qwen2.5-3B Model

## Overview

This guide explains how to fine-tune the Qwen2.5-3B model with your company dataset. Since direct fine-tuning of GGUF models is not supported, we'll use alternative approaches.

## Current Setup Status

✅ **Model**: Qwen2.5-3B-Instruct-Q4_K_M.gguf available
✅ **Dataset**: 262 Q&A pairs prepared in training_data.jsonl
✅ **Tools**: llama.cpp built and available
✅ **RAG Index**: Simple keyword-based index created

## Approach 1: Using Ollama with RAG (Current Implementation)

Your current setup already provides a powerful solution:

1. **Model Access**: Through Ollama as `qwen2.5:3b`
2. **Dataset Integration**: Via simple RAG system
3. **Voice Interface**: Complete STT/TTS pipeline

This approach is recommended for immediate use.

## Approach 2: Actual Fine-tuning (Advanced)

For true fine-tuning, follow these steps:

### Step 1: Get Original Hugging Face Model

```bash
# Install huggingface hub
pip install huggingface-hub

# Download the original Qwen2.5-3B model
# Note: You'll need to authenticate with Hugging Face
huggingface-cli login

# Download model (example - adjust for actual Qwen2.5-3B path)
huggingface-cli download Qwen/Qwen2.5-3B-Instruct --revision main
```

### Step 2: Prepare Environment

```bash
# Install required packages
pip install transformers datasets peft bitsandbytes accelerate
```

### Step 3: Fine-tuning Script

Create `actual_finetune.py`:

```python
#!/usr/bin/env python3
"""
Actual fine-tuning script for Qwen2.5-3B using Hugging Face and LoRA
"""

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments, Trainer
from datasets import Dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
import json

def load_dataset(file_path):
    """Load and prepare dataset for fine-tuning."""
    with open(file_path, 'r') as f:
        lines = f.readlines()
    
    data = [json.loads(line) for line in lines]
    
    # Format for instruction tuning
    formatted_data = []
    for item in data:
        prompt = f"### Instruction:\n{item['instruction']}\n\n### Input:\n{item['input']}\n\n### Response:\n"
        formatted_data.append({
            'prompt': prompt,
            'response': item['output']
        })
    
    return formatted_data

def tokenize_data(data, tokenizer, max_length=512):
    """Tokenize the dataset."""
    prompts = [item['prompt'] for item in data]
    responses = [item['response'] for item in data]
    
    # Tokenize prompts and responses
    prompt_tokens = tokenizer(prompts, truncation=True, padding=True, max_length=max_length)
    response_tokens = tokenizer(responses, truncation=True, padding=True, max_length=max_length)
    
    # Combine tokens
    input_ids = []
    attention_masks = []
    
    for i in range(len(prompt_tokens['input_ids'])):
        input_id = prompt_tokens['input_ids'][i] + response_tokens['input_ids'][i]
        attention_mask = prompt_tokens['attention_mask'][i] + response_tokens['attention_mask'][i]
        
        # Truncate if too long
        if len(input_id) > max_length:
            input_id = input_id[:max_length]
            attention_mask = attention_mask[:max_length]
        
        input_ids.append(input_id)
        attention_masks.append(attention_mask)
    
    return {
        'input_ids': input_ids,
        'attention_mask': attention_masks
    }

def main():
    """Main fine-tuning function."""
    # Load model and tokenizer
    model_name = "Qwen/Qwen2.5-3B-Instruct"  # Adjust to actual path
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16,
        device_map="auto"
    )
    
    # Prepare model for k-bit training
    model = prepare_model_for_kbit_training(model)
    
    # Configure LoRA
    lora_config = LoraConfig(
        r=8,
        lora_alpha=16,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM"
    )
    
    # Apply LoRA to model
    model = get_peft_model(model, lora_config)
    
    # Load and prepare dataset
    dataset_path = "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/training_data.jsonl"
    raw_data = load_dataset(dataset_path)
    tokenized_data = tokenize_data(raw_data, tokenizer)
    
    # Create dataset
    dataset = Dataset.from_dict(tokenized_data)
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir="/home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model",
        per_device_train_batch_size=4,
        gradient_accumulation_steps=4,
        num_train_epochs=3,
        learning_rate=2e-4,
        fp16=True,
        logging_steps=10,
        save_steps=100,
        save_total_limit=2,
        report_to="none"
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
        tokenizer=tokenizer
    )
    
    # Start training
    trainer.train()
    
    # Save model
    trainer.save_model()
    tokenizer.save_pretrained("/home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model")

if __name__ == "__main__":
    main()
```

### Step 4: Convert Fine-tuned Model to GGUF

After fine-tuning, convert back to GGUF format:

```bash
# Navigate to llama.cpp directory
cd /home/raai/development/raai-llm/llama.cpp

# Convert Hugging Face model to GGUF
python convert_hf_to_gguf.py \
    --outfile /home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model/qwen2.5-3b-finetuned.gguf \
    /home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model
```

### Step 5: Quantize Model (Optional)

```bash
# Quantize to Q4_K_M format for smaller size
./bin/llama-quantize \
    /home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model/qwen2.5-3b-finetuned.gguf \
    /home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model/qwen2.5-3b-finetuned-Q4_K_M.gguf \
    Q4_K_M
```

## Approach 3: Using QLoRA for Efficient Fine-tuning

QLoRA allows fine-tuning with minimal memory requirements:

```bash
# Install required packages
pip install git+https://github.com/huggingface/transformers.git
pip install git+https://github.com/huggingface/peft.git
pip install git+https://github.com/huggingface/accelerate.git
pip install bitsandbytes

# Run QLoRA fine-tuning
python -m torch.distributed.run \
    --nproc_per_node=1 \
    actual_finetune.py \
    --model_name_or_path Qwen/Qwen2.5-3B-Instruct \
    --dataset_path /home/raai/development/raai-llm/raspberry_pi_voice_assistant/training_data.jsonl \
    --output_dir /home/raai/development/raai-llm/raspberry_pi_voice_assistant/qlora_finetuned \
    --lora_r 64 \
    --lora_alpha 16 \
    --lora_dropout 0.1 \
    --bits 4 \
    --double_quant \
    --quant_type nf4 \
    --learning_rate 0.0002 \
    --batch_size 4 \
    --micro_batch_size 1 \
    --num_epochs 3 \
    --val_set_size 0.1 \
    --cutoff_len 512
```

## Recommendations

### For Immediate Use:
1. Continue using the current RAG + Ollama setup
2. Expand your dataset for better coverage
3. Improve the RAG system with better indexing

### For Advanced Fine-tuning:
1. Obtain the original Hugging Face model
2. Use QLoRA for memory-efficient fine-tuning
3. Convert the result back to GGUF format

## Performance Tips

1. **Dataset Quality**: Ensure high-quality, diverse examples
2. **Prompt Engineering**: Use consistent prompt formats
3. **Validation**: Always test with held-out examples
4. **Monitoring**: Track loss and perplexity during training

## Troubleshooting

### Common Issues:
1. **Memory Errors**: Use QLoRA or reduce batch size
2. **Authentication**: Ensure Hugging Face token is set
3. **Model Loading**: Check model path and permissions
4. **CUDA Issues**: Verify GPU drivers and CUDA installation

### Solutions:
1. **Reduce Batch Size**: From 4 to 1 if needed
2. **Use CPU**: Add `--no_cuda` flag for CPU-only training
3. **Increase Swap**: Add swap space for memory-intensive operations
4. **Check Disk Space**: Ensure adequate space for model files

## Conclusion

Your current setup with RAG + Ollama provides an excellent foundation. For true fine-tuning, follow the advanced approaches outlined above. The key is to start with the original Hugging Face model, apply LoRA/QLoRA fine-tuning, and convert back to GGUF format for use with llama.cpp.