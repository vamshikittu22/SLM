# Requirements: Local SLM

**Defined:** 2026-03-04
**Core Value:** Provide fast, private, local AI-assisted coding capabilities without external API dependencies or costs

## v1 Requirements

Requirements for initial setup and verification. Each maps to roadmap phases.

### Environment Setup

- [ ] **ENV-01**: Python version verified (3.10+ required)
- [ ] **ENV-02**: Virtual environment created in project directory
- [ ] **ENV-03**: Virtual environment activated
- [ ] **ENV-04**: All dependencies from requirements.txt installed successfully
- [ ] **ENV-05**: Package installation verified (no import errors)

### Ollama Verification

- [ ] **OLL-01**: Ollama service running at http://localhost:11434
- [ ] **OLL-02**: qwen2.5-coder:3b model available in ollama list
- [ ] **OLL-03**: Test prompt returns valid response via ollama run

### Benchmark

- [ ] **BENCH-01**: benchmark.py runs without errors
- [ ] **BENCH-02**: All 10 prompts complete successfully
- [ ] **BENCH-03**: benchmark_results.csv created with valid data
- [ ] **BENCH-04**: Performance metrics reported (tokens/sec, latency, success rate)

### Server Startup

- [ ] **SRV-01**: FastAPI server starts via uvicorn without errors
- [ ] **SRV-02**: Server running on http://localhost:8000
- [ ] **SRV-03**: Swagger UI accessible at /docs
- [ ] **SRV-04**: Health endpoint returns status

### Endpoint Testing

- [ ] **API-01**: GET /health returns connection status and model list
- [ ] **API-02**: GET /models returns available Ollama models
- [ ] **API-03**: POST /generate returns code for "prime number function" prompt
- [ ] **API-04**: POST /generate/structured returns JSON for "React hook" prompt

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Feature Extensions

- **FEAT-01**: Streaming text generation via SSE
- **FEAT-02**: System prompt support for coding personas
- **FEAT-03**: JSON schema structured outputs
- **FEAT-04**: Chat/conversation endpoint with history
- **FEAT-05**: Web UI for interactive chat

### Configuration

- **CFG-01**: Configurable timeout (currently hardcoded 120s)
- **CFG-02**: Environment variable support for Ollama URL
- **CFG-03**: Context window limit configuration

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Image/audio generation | Out of scope for coding assistant |
| Model training/fine-tuning | Ollama handles this separately |
| User authentication | Personal localhost tool |
| Web UI | Deferred to v2, many alternatives exist |
| OpenAI API compatibility | Adds maintenance burden |
| Multi-user support | Personal dev tool assumption |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| ENV-01 | Phase 1 | Pending |
| ENV-02 | Phase 1 | Pending |
| ENV-03 | Phase 1 | Pending |
| ENV-04 | Phase 1 | Pending |
| ENV-05 | Phase 1 | Pending |
| OLL-01 | Phase 2 | Pending |
| OLL-02 | Phase 2 | Pending |
| OLL-03 | Phase 2 | Pending |
| BENCH-01 | Phase 3 | Pending |
| BENCH-02 | Phase 3 | Pending |
| BENCH-03 | Phase 3 | Pending |
| BENCH-04 | Phase 3 | Pending |
| SRV-01 | Phase 4 | Pending |
| SRV-02 | Phase 4 | Pending |
| SRV-03 | Phase 4 | Pending |
| SRV-04 | Phase 4 | Pending |
| API-01 | Phase 5 | Pending |
| API-02 | Phase 5 | Pending |
| API-03 | Phase 5 | Pending |
| API-04 | Phase 5 | Pending |

**Coverage:**
- v1 requirements: 20 total
- Mapped to phases: 20
- Unmapped: 0 ✓

---
*Requirements defined: 2026-03-04*
*Last updated: 2026-03-04 after initial definition*
