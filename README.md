# Raspberry Pi 4 Voice Assistant

This is a privacy-focused voice assistant designed for Raspberry Pi 4 that runs entirely offline. It uses the Qwen2.5-3B-Instruct model for natural language understanding and can answer questions about your company using the provided dataset.

## Features

- **Offline Operation**: Runs completely locally with no internet required
- **Speech Recognition**: Uses faster-whisper for accurate speech-to-text conversion
- **Natural Language Understanding**: Powered by Qwen2.5-3B-Instruct (3B parameter model)
- **Company Knowledge**: Uses Retrieval-Augmented Generation (RAG) to answer company-specific questions
- **Text-to-Speech**: Provides spoken responses using espeak-ng
- **Privacy First**: All processing happens locally, no data leaves your device

## Hardware Requirements

- Raspberry Pi 4 (4GB RAM or higher recommended)
- USB microphone
- Speaker or headphones
- MicroSD card (16GB or larger)

## Directory Structure

```
raspberry_pi_voice_assistant/
├── README.md
├── requirements.txt
├── setup.sh
├── company_assistant.py
├── rag_setup.py
├── finetune_setup.py
├── convert_model.sh
├── run_finetuning.sh
├── training_config.json
├── training_data.jsonl
├── qa_index.faiss
├── qa_data.pkl
├── model/
│   └── Qwen2.5-3B-Instruct-Q4_K_M.gguf
└── dataset/
    ├── READYASSIST_QA.json
    ├── policy.json
    └── policy_qns.json
```

## Installation

1. **Install system dependencies**:
   ```bash
   sudo apt update
   sudo apt install -y python3-pip python3-venv portaudio19-dev python3-pyaudio ffmpeg espeak-ng alsa-utils
   ```

2. **Set up the virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Install Ollama** (if not already installed):
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   sudo systemctl enable --now ollama
   ```

4. **Verify the Qwen model is available**:
   ```bash
   ollama list | grep qwen2.5
   ```
   
   If not present, pull the model:
   ```bash
   ollama pull qwen2.5:3b
   ```

5. **Build the RAG index**:
   ```bash
   python rag_setup.py
   ```

## Usage

### Running the Voice Assistant

1. **Activate the virtual environment**:
   ```bash
   source .venv/bin/activate
   ```

2. **Run the assistant**:
   ```bash
   python company_assistant.py
   ```

3. **Speak when prompted** - the assistant will listen for 5 seconds
4. **Say "exit", "quit", or "stop" to end the conversation**

### Running in Background

```bash
nohup python company_assistant.py > assistant.log 2>&1 &
```

## Dataset

The assistant uses JSON files in the `dataset/` directory for company-specific knowledge. The format should be:

```json
[
  {
    "question": "What is our company mission?",
    "answer": "To provide innovative solutions..."
  },
  {
    "query": "How do I submit an expense report?",
    "response": "Use the online expense system..."
  }
]
```

## Fine-tuning (Advanced)

The assistant supports fine-tuning the model with your company data:

1. **Prepare the dataset**:
   ```bash
   python finetune_setup.py
   ```

2. **Convert the model** (if needed):
   ```bash
   ./convert_model.sh
   ```

3. **Run fine-tuning**:
   ```bash
   ./run_finetuning.sh
   ```

Note: Direct GGUF fine-tuning is not typically supported. For actual fine-tuning, you would need to:
1. Convert the GGUF model to Hugging Face format
2. Use a framework like QLoRA for efficient fine-tuning
3. Quantize the fine-tuned model back to GGUF format

## Troubleshooting

### Audio Issues
- Check that your microphone and speaker are properly connected
- Verify audio devices with: `arecord -l` and `aplay -l`
- Test recording: `arecord -D pulse -f cd test.wav` (Ctrl+C to stop)
- Test playback: `aplay test.wav`

### Model Issues
- Ensure Ollama is running: `systemctl status ollama`
- Check available models: `ollama list`
- Restart Ollama if needed: `sudo systemctl restart ollama`

### Performance
- The assistant uses approximately 3-4GB of RAM
- Responses typically take 15-30 seconds on a Raspberry Pi 4
- For faster responses, consider using a smaller model variant

## Customization

You can customize the assistant by modifying:
- `company_assistant.py` - Main assistant logic
- `dataset/` - Company-specific Q&A data
- `SYSTEM_PROMPT` in the code - Personality and behavior
- TTS settings in the `tts()` function

## License

This project is provided as part of the RAAI-LLM system and follows the same licensing terms.