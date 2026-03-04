# Local SLM

## What This Is

A personal development tool that provides a local REST API server for interacting with Small Language Models via Ollama. Built with FastAPI, it enables code generation, explanation, review, test generation, and documentation tasks using the qwen2.5-coder:3b model running entirely on local hardware.

## Core Value

Provide fast, private, local AI-assisted coding capabilities without external API dependencies or costs.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Environment setup (venv, dependencies installed)
- [ ] Ollama connection verified and working
- [ ] Benchmark script runs successfully with performance metrics
- [ ] FastAPI server starts and serves all endpoints
- [ ] All API endpoints tested and functional (/health, /models, /generate, /generate/structured)

### Out of Scope

- Web UI — deferred, API-only for v1
- VS Code/editor integration — future enhancement
- Multiple model support beyond qwen2.5-coder:3b — not needed for initial setup
- Streaming responses — basic implementation first
- Authentication/security — local-only tool

## Context

**Environment:**
- Windows 11, 16GB RAM, no GPU, 256GB SSD
- Ollama installed and running at http://localhost:11434
- Model: qwen2.5-coder:3b (3B parameter coding model)
- Python environment with FastAPI, httpx, uvicorn, pydantic

**Existing Code:**
The project has 5 fully-implemented files:
- `main.py` — FastAPI server with 4 endpoints (/health, /models, /generate, /generate/structured)
- `models.py` — Pydantic schemas for all request/response types
- `benchmark.py` — Performance benchmarking script (10 prompts)
- `requirements.txt` — Python dependencies
- `README.md` — Documentation

**Goal:**
Get the existing implementation running and verified, then extend with Web UI in future milestone.

## Constraints

- **Hardware**: No GPU — CPU-only inference, expect ~10-30 tokens/sec
- **Model**: qwen2.5-coder:3b only — already installed in Ollama
- **Scope**: Setup and verification only — no new features for v1
- **Environment**: Windows 11 — use Windows-compatible commands

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Use Ollama for model serving | Already installed, handles model management, simple HTTP API | — Pending |
| FastAPI for REST server | Modern Python framework, auto-docs, async support | — Pending |
| qwen2.5-coder:3b model | Optimized for coding tasks, fits in 16GB RAM | — Pending |
| API-only for v1 | Get working first, add UI later | — Pending |

---
*Last updated: 2026-03-04 after initialization*
