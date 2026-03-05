# Local SLM (Small Language Model) API

A lightweight FastAPI server for interacting with Small Language Models running locally via [Ollama](https://ollama.ai).

## Prerequisites

- **Python 3.10+**
- **Ollama** installed and running at `http://localhost:11434`
- A model pulled (e.g., `ollama pull qwen2.5-coder:3b`)

## Quick Start

```bash
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the API server
uvicorn main:app --reload --port 8000
```

## API Endpoints

| Method | Endpoint               | Description                          |
|--------|------------------------|--------------------------------------|
| GET    | `/health`              | Health check + Ollama connectivity   |
| GET    | `/models`              | List available Ollama models         |
| POST   | `/generate`            | Generate text from a prompt          |
| POST   | `/generate/structured` | Generate structured JSON output      |

## Benchmarking

```bash
python benchmark.py
```

Results are saved to `benchmark_results.csv`.

## Tech Stack

- **FastAPI** — async web framework
- **httpx** — async HTTP client for Ollama API
- **Pydantic** — request/response validation
- **Ollama** — local model runtime
