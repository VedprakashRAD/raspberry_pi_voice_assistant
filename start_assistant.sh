#!/bin/bash
#
# Simple startup script for the Raspberry Pi Voice Assistant

echo "Starting Raspberry Pi Voice Assistant..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

# Check if Ollama is running
if ! pgrep -x "ollama" > /dev/null; then
    echo "Starting Ollama service..."
    sudo systemctl start ollama
    sleep 5
fi

# Check if Qwen model is available
if ! ollama list | grep -q "qwen2.5:3b"; then
    echo "Qwen2.5:3b model not found. Pulling model..."
    ollama pull qwen2.5:3b
fi

# Run the assistant
echo "Running voice assistant..."
echo "Say 'exit', 'quit', or 'stop' to end the conversation."
python company_assistant.py