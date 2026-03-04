# Technology Stack

**Project:** Local SLM API with Ollama
**Researched:** March 4, 2026
**Target Environment:** Windows 11, 16GB RAM, CPU-only (no GPU)
**Model:** qwen2.5-coder:3b

## Recommended Stack

### Runtime & Model Server

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| **Python** | 3.12+ | Runtime | Modern Python with performance improvements. Python 3.10+ required by latest pytest and pydantic-settings. 3.12 offers 5-15% speed improvement over 3.11. | HIGH |
| **Ollama** | 0.17.x | LLM inference server | The de facto standard for running local LLMs. Native Windows support since Feb 2024. Handles model loading, inference, OpenAI-compatible API. v0.17.6 is latest (Mar 2026) with tool calling, structured outputs, streaming. | HIGH |

### Core Framework

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| **FastAPI** | 0.135.x | Web framework | Project already uses FastAPI. Industry standard for Python APIs. Auto-generated OpenAPI docs, async-native, Pydantic integration. v0.135.1 is latest (Feb 2026). | HIGH |
| **Pydantic** | 2.12.x | Data validation | Required by FastAPI. Type-safe request/response validation. v2.12.5 is latest with Rust-powered validation. Used by 8000+ packages including FastAPI, OpenAI, LangChain. | HIGH |
| **Uvicorn** | 0.30+ | ASGI server | Standard server for FastAPI. Handles HTTP/1.1 and WebSockets. Auto-reload in development. | HIGH |

### Ollama Integration

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| **ollama** (Python) | 0.6.1 | Official Ollama client | Official library from Ollama team. Sync and async clients, streaming support, type hints, all Ollama API features. Released Nov 2025, 33k+ dependents. | HIGH |

### Supporting Libraries

| Library | Version | Purpose | When to Use | Confidence |
|---------|---------|---------|-------------|------------|
| **pydantic-settings** | 2.13.x | Configuration management | Environment variables, .env files. Type-safe config with Pydantic. v2.13.1 latest (Feb 2026). | HIGH |
| **httpx** | 0.28.x | HTTP client | Testing API endpoints, making requests. Async support, requests-compatible API. v0.28.1 stable (Dec 2024). | HIGH |
| **python-dotenv** | 1.0.x | .env file loading | Development environment config. Automatically loaded by pydantic-settings if installed. | MEDIUM |

### Development & Testing

| Library | Version | Purpose | Why | Confidence |
|---------|---------|---------|-----|------------|
| **pytest** | 9.0.x | Testing framework | Standard Python testing. v9.0.2 latest (Dec 2025). Python 3.10+ required. | HIGH |
| **pytest-asyncio** | 0.23+ | Async test support | FastAPI and ollama both support async operations. | MEDIUM |
| **ruff** | 0.3+ | Linting & formatting | Fast Rust-based linter. Replaces flake8, isort, black. | MEDIUM |

## Alternatives Considered

| Category | Recommended | Alternative | Why Not |
|----------|-------------|-------------|---------|
| **LLM Server** | Ollama | LM Studio, llama.cpp | Ollama is simpler, better Windows support, OpenAI-compatible API built-in. LM Studio is GUI-focused. llama.cpp requires more setup. |
| **Web Framework** | FastAPI | Flask, Django | Project already uses FastAPI. Flask lacks async, Django is overkill for API-only. |
| **Ollama Client** | `ollama` library | Direct HTTP calls | Official library handles streaming, error handling, typing. Less boilerplate. |
| **Testing** | pytest | unittest | pytest is more concise, better fixtures, better async support. |
| **HTTP Client** | httpx | requests | httpx supports async, better for testing FastAPI apps. requests would work but no async. |

## What NOT to Use

| Technology | Why Not |
|------------|---------|
| **LangChain** | Overkill for direct Ollama API wrapper. Adds significant complexity and dependencies. Use only if you need RAG, chains, agents. |
| **transformers** (HuggingFace) | Ollama handles model loading/inference. transformers would duplicate this. |
| **vLLM, TGI** | Production inference servers that need GPU. Ollama is simpler for local CPU use. |
| **Flask** | No async support, worse Pydantic integration than FastAPI. |
| **requests** | No async support. Use httpx for consistency with async FastAPI. |
| **SQLAlchemy/Database** | No persistence needed for simple API wrapper. Add later if needed. |

## Memory Considerations (16GB RAM, CPU-only)

The qwen2.5-coder:3b model is well-suited for this setup:

| Model Size | RAM Required | Status |
|------------|--------------|--------|
| 3B parameters (Q4) | ~3-4 GB | ✅ Works well |
| 7B parameters | ~5-8 GB | ⚠️ Possible but slower |
| 13B+ parameters | 10+ GB | ❌ Not recommended |

**Why qwen2.5-coder:3b is good for this setup:**
- Small enough for CPU-only inference (~2-3 tokens/sec expected)
- Optimized for code tasks
- Fits comfortably with OS and FastAPI overhead

## Installation

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Core dependencies
pip install fastapi>=0.135.0 uvicorn>=0.30.0 pydantic>=2.12.0

# Ollama integration  
pip install ollama>=0.6.0

# Configuration
pip install pydantic-settings>=2.13.0 python-dotenv>=1.0.0

# Development/Testing
pip install pytest>=9.0.0 pytest-asyncio>=0.23.0 httpx>=0.28.0

# Optional: Linting
pip install ruff>=0.3.0
```

Or with requirements.txt:
```
fastapi>=0.135.0
uvicorn[standard]>=0.30.0
pydantic>=2.12.0
ollama>=0.6.0
pydantic-settings>=2.13.0
python-dotenv>=1.0.0
```

Dev requirements:
```
pytest>=9.0.0
pytest-asyncio>=0.23.0
httpx>=0.28.0
ruff>=0.3.0
```

## Project Structure (Recommended)

```
SLM/
├── src/
│   ├── __init__.py
│   ├── main.py           # FastAPI app entry point
│   ├── config.py         # Pydantic settings
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py     # API endpoints
│   └── services/
│       ├── __init__.py
│       └── ollama.py     # Ollama client wrapper
├── tests/
│   ├── __init__.py
│   ├── conftest.py       # pytest fixtures
│   └── test_api.py
├── .env                  # Environment config (gitignored)
├── .env.example          # Example config (committed)
├── pyproject.toml        # Project config
└── requirements.txt
```

## Sources

**Official Documentation (HIGH confidence):**
- Ollama releases: https://github.com/ollama/ollama/releases (v0.17.6, Mar 2026)
- FastAPI release notes: https://fastapi.tiangolo.com/release-notes/ (v0.135.x)
- Pydantic docs: https://docs.pydantic.dev/latest/ (v2.12.5)
- Uvicorn docs: https://uvicorn.org/
- ollama-python: https://github.com/ollama/ollama-python (v0.6.1)
- pydantic-settings: https://pypi.org/project/pydantic-settings/ (v2.13.1)
- pytest: https://pypi.org/project/pytest/ (v9.0.2)
- httpx: https://pypi.org/project/httpx/ (v0.28.1)

**Verified via PyPI release dates and official GitHub releases.**
