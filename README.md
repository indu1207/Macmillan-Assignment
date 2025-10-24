# Python AI CLI Tool (Ollama)

A small Python CLI that interacts with a locally running Ollama instance via its REST API.

## Features
- `list` — lists local and running Ollama models.
- `run` — send a prompt to a model and print the response.

## Requirements
- Python 3.8+
- `requests` (install via `pip install requests`)
- Ollama installed and running locally (API listens on `http://localhost:11434` by default).

## Usage
```bash
# show help
python cli.py --help

# list local tags (downloaded models)
python cli.py list --local

# list running models (in memory)
python cli.py list --running

# send a prompt to a model
python cli.py run --model llama3:latest "Why is the sky blue?"

# or interactive prompt
python cli.py run --model llama3:latest
```

## Notes
- This CLI hits the Ollama REST API endpoints documented at https://docs.ollama.com/api
- If Ollama is not running or the port is blocked, the tool will print a helpful error.
