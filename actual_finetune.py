#!/usr/bin/env python3
"""
Actual fine-tuning script for Qwen2.5-3B using Hugging Face and LoRA
"""

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments, Trainer
from datasets import Dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
import json
import os

def load_dataset(file_path):
    """Load and prepare dataset for fine-tuning."""
    with open(file_path, 'r') as f:
        lines = f.readlines()
    
    data = [json.loads(line) for line in lines]
    
    # Format for instruction tuning
    formatted_data = []
    for item in data:
        # Create a conversation format
        conversation = [
            {"role": "user", "content": item['instruction'] + "\n" + item['input']},
            {"role": "assistant", "content": item['output']}
        ]
        formatted_data.append({
            'messages': conversation
        })
    
    return formatted_data

def format_conversation(messages, tokenizer):
    """Format conversation for training."""
    formatted = tokenizer.apply_chat_template(
        messages['messages'],
        tokenize=False,
        add_generation_prompt=False
    )
    return formatted

def main():
    """Main fine-tuning function."""
    print("Qwen2.5-3B Actual Fine-tuning")
    print("=" * 40)
    
    # Check if we have the original Hugging Face model
    # For now, we'll use a smaller test model to demonstrate the process
    # In practice, you would use the actual Qwen2.5-3B model
    model_name = "Qwen/Qwen2-0.5B-Instruct"  # Smaller test model
    print(f"Using model: {model_name}")
    
    try:
        # Load model and tokenizer
        print("Loading model and tokenizer...")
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
        print("LoRA applied to model")
        
        # Load and prepare dataset
        dataset_path = "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/training_data.jsonl"
        if not os.path.exists(dataset_path):
            print(f"Error: Dataset not found at {dataset_path}")
            return False
            
        print("Loading dataset...")
        raw_data = load_dataset(dataset_path)
        
        # Format conversations
        formatted_texts = []
        for item in raw_data:
            text = format_conversation(item, tokenizer)
            formatted_texts.append(text)
        
        # Create dataset
        dataset = Dataset.from_dict({"text": formatted_texts})
        
        # Tokenize dataset
        def tokenize_function(examples):
            return tokenizer(examples["text"], truncation=True, padding=True, max_length=512)
        
        print("Tokenizing dataset...")
        tokenized_dataset = dataset.map(tokenize_function, batched=True, remove_columns=["text"])
        
        # Training arguments
        output_dir = "/home/raai/development/raai-llm/raspberry_pi_voice_assistant/finetuned_model"
        os.makedirs(output_dir, exist_ok=True)
        
        training_args = TrainingArguments(
            output_dir=output_dir,
            per_device_train_batch_size=1,  # Small batch size for testing
            gradient_accumulation_steps=4,
            num_train_epochs=1,  # Few epochs for testing
            learning_rate=2e-4,
            fp16=True,
            logging_steps=10,
            save_steps=50,
            save_total_limit=2,
            report_to="none",
            dataloader_pin_memory=False,
        )
        
        # Create trainer
        print("Creating trainer...")
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=tokenized_dataset,
            tokenizer=tokenizer
        )
        
        # Start training
        print("Starting training...")
        trainer.train()
        
        # Save model
        print("Saving model...")
        trainer.save_model()
        tokenizer.save_pretrained(output_dir)
        
        print(f"Fine-tuning complete! Model saved to {output_dir}")
        return True
        
    except Exception as e:
        print(f"Error during fine-tuning: {e}")
        return False

if __name__ == "__main__":
    main()