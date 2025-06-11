# IT Assistant

A powerful local LLM-powered IT operations assistant that helps with Windows server administration, network configuration, and system management tasks. This project provides an interactive interface to interact with local language models for IT operations and technical support.

## Features

- Completely offline operation using local LLMs
- Specialized in IT operations:
  - Windows Server setup and configuration
  - Active Directory user and group management
  - Network share creation and permissions
  - Printer and scanner sharing
  - Network troubleshooting
  - Security best practices
- Rich terminal interface with colored output
- Automatic conversation history saving
- Interactive command-line interface
- Safe and secure local processing

## Prerequisites

- Python 3.8 or higher
- [Ollama](https://ollama.ai/) installed and running
- At least 8GB of free RAM (16GB recommended)

## Installation

1. Clone this repository:
```bash
git clone <your-repo-url>
cd it-assistant
```

2. Install the required Python packages:
```bash
pip install -r requirements.txt
```

3. Pull the recommended model:
```bash
# Pull the recommended model (CodeLlama)
ollama pull codellama

# Or for a smaller model that still works well
ollama pull mistral
```

## Usage

Run the assistant with:
```bash
python it_assistant.py
```

### Important Notes

- Always ensure Ollama is running before starting the assistant
- Type 'exit' to quit the assistant
- Type 'clear' to start a new conversation
- Type 'mode' to switch between different modes

### Conversation History

- All conversations are automatically saved in the `conversations` directory
- Each conversation is saved as a Markdown file with timestamp
- Starting a new conversation with 'clear' creates a new file
- You can find your conversation files in the `conversations` folder after exiting

## Model Selection

The assistant uses CodeLlama by default, which is well-suited for technical operations. You can also use Mistral for a smaller memory footprint.

## Memory Requirements

- CodeLlama: ~8GB RAM
- Mistral: ~4GB RAM

Choose the model based on your available system resources.

## Project Structure

- `it_assistant.py`: Main application file
- `requirements.txt`: Python package dependencies
- `README.md`: This documentation file
- `conversations/`: Directory for saved conversations

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [Ollama](https://ollama.ai/) for providing the local LLM infrastructure
- [Typer](https://typer.tiangolo.com/) for the CLI framework
- [Rich](https://github.com/Textualize/rich) for the beautiful terminal interface 