#!/bin/bash
# Setup script for MeetingNotesAI

set -e

echo "MeetingNotesAI Setup"
echo "===================="
echo ""

# Check if UV is installed
if ! command -v uv &> /dev/null; then
    echo "UV not found. Installing UV..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo "Please restart your shell and run this script again."
    exit 0
fi

echo "Installing Python dependencies..."
uv sync

echo ""
echo "Checking Ollama installation..."
if ! command -v ollama &> /dev/null; then
    echo "WARNING: Ollama not found!"
    echo "Please install Ollama from: https://ollama.ai"
    echo ""
else
    echo "Ollama found!"
    echo "Pulling llama3.2 model (this may take a while)..."
    ollama pull llama3.2
fi

echo ""
echo "Running setup check..."
uv run meeting-notes setup

echo ""
echo "Setup complete! You can now use:"
echo "  uv run meeting-notes transcribe <audio-file>"
echo "  uv run meeting-notes record"
