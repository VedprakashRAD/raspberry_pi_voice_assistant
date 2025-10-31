#!/bin/bash
#
# Setup script for Raspberry Pi Voice Assistant
# This script installs all required dependencies and prepares the environment

set -e  # Exit on any error

echo "Setting up Raspberry Pi Voice Assistant..."

# Update package list
echo "Updating package list..."
sudo apt update

# Install system dependencies
echo "Installing system dependencies..."
sudo apt install -y python3-pip python3-venv portaudio19-dev python3-pyaudio ffmpeg espeak-ng alsa-utils

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Build RAG index
echo "Building RAG index..."
python rag_setup.py

# Verify Ollama is installed and model is available
echo "Verifying Ollama installation..."
if ! command -v ollama &> /dev/null; then
    echo "Ollama not found. Installing Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
    sudo systemctl enable --now ollama
else
    echo "Ollama is already installed"
fi

# Check if Qwen model is available
echo "Checking for Qwen model..."
if ollama list | grep -q "qwen2.5:3b"; then
    echo "Qwen2.5:3b model is already available"
else
    echo "Pulling Qwen2.5:3b model..."
    ollama pull qwen2.5:3b
fi

echo "Setup complete!"
echo ""
echo "To run the voice assistant:"
echo "1. Activate the virtual environment: source .venv/bin/activate"
echo "2. Run the assistant: python company_assistant.py"
echo ""
echo "To run in background:"
echo "nohup python company_assistant.py > assistant.log 2>&1 &"