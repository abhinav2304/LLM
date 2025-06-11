#!/bin/bash

# Exit on any error
set -e

echo "Starting IT Assistant..."

# Change to the project directory
cd "$(dirname "$0")"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "Installing dependencies..."
    pip install -r requirements.txt
else
    # Activate the virtual environment
    source venv/bin/activate
fi

# Check if Ollama is running
if ! pgrep -x "ollama" > /dev/null; then
    echo "Error: Ollama is not running. Please start Ollama first."
    echo "You can start Ollama from Applications or run 'ollama serve' in a terminal."
    exit 1
fi

# Run the assistant
echo "Starting IT Assistant..."
python it_assistant.py 