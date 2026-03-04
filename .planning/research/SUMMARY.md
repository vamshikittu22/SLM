# Project Research Summary

**Project:** Local SLM API with Ollama
**Domain:** Local LLM/SLM API Server for Coding Assistance
**Researched:** March 4, 2026
**Confidence:** HIGH

## Executive Summary

This project is a FastAPI-based API wrapper around Ollama for local code assistance using the qwen2.5-coder:3b model on a Windows 11 system with 16GB RAM and CPU-only inference. The existing codebase already has a solid foundation with health checks, model listing, text generation, and basic structured output. The recommended approach is to complete the missing table-stakes features (streaming, system prompts) before adding coding-specific differentiators (FIM code completion, chat endpoint, JSON schema validation).

The primary risk is **CPU performance expectations mismatch**: expect 1-5 tokens/second, not GPU-speed generation. This mandates streaming responses for all user-facing endpoints and generous timeouts (60-120s). Secondary risks include memory exhaustion from context window misconfiguration and blocking async endpoints with synchronous Ollama calls. Both are preventable with proper patterns that are well-documented.

Overall, this is a well-scoped project with high-confidence research. The stack is mature (FastAPI, Pydantic, ollama-python), patterns are established, and the existing codebase demonstrates working Ollama integration. The roadmap should focus on filling feature gaps rather than architectural changes.

## Key Findings

### Recommended Stack

The stack is well-chosen and production-ready. Python 3.12+ with FastAPI 0.135.x provides the async foundation needed for non-blocking Ollama calls. The official `ollama` Python library (0.6.1) handles all Ollama API features including streaming, async, and type hints.

**Core technologies:**
- **Python 3.12+**: Runtime with 5-15% performance improvement over 3.11
- **FastAPI 0.135.x**: Async-native web framework with auto-generated OpenAPI docs
- **Ollama 0.17.x**: De facto standard for local LLM inference, native Windows support
- **ollama-python 0.6.1**: Official async client with streaming support
- **Pydantic 2.12.x**: Type-safe validation with JSON schema export for structured outputs
- **pydantic-settings 2.13.x**: Environment-based configuration management

**Do NOT use:** LangChain (overkill), transformers (Ollama handles inference), requests (no async), databases (no persistence needed).

### Expected Features

**Must have (table stakes):**
- Health check endpoint — Already implemented
- List models — Already implemented
- Text generation (non-streaming) — Already implemented
- **Streaming text generation** — NOT implemented, critical for UX
- **System prompt support** — NOT exposed, quick win
- Temperature and max tokens control — Already implemented
- JSON mode — Partially implemented

**Should have (competitive for coding assistance):**
- JSON schema structured outputs — Upgrade from basic JSON mode
- Code completion with suffix (FIM) — IDE integration capability
- Chat/conversation endpoint — Multi-turn coding discussions
- Reproducible outputs (seed) — Testing determinism
- Thinking/reasoning mode — Complex problem solving

**Defer (v2+):**
- Tool/function calling — High complexity, needs solid chat foundation
- OpenAI API compatibility — Nice-to-have but maintenance burden
- Embeddings generation — Separate use case (RAG)

### Architecture Approach

The architecture is a clean three-layer design: Client Layer (HTTP) → API Layer (FastAPI with Pydantic models) → Inference Layer (Ollama with llama.cpp). The existing codebase correctly uses lifespan-managed httpx client for connection pooling and Pydantic models for request/response validation.

**Major components:**
1. **API Layer (FastAPI)** — HTTP routing, validation, error handling
2. **Request/Response Models (Pydantic)** — Contracts, validation, JSON schema generation
3. **HTTP Client (httpx AsyncClient)** — Connection-pooled async calls to Ollama
4. **Ollama Server** — Model management, inference, response streaming

**Key patterns to follow:**
- Lifespan-managed HTTP client (already implemented)
- Typed Pydantic models for all endpoints (already implemented)
- JSON schema for structured outputs (enhancement needed)
- Graceful degradation on health checks (already implemented)
- Centralized configuration (enhancement needed)

### Critical Pitfalls

1. **CPU Performance Expectations** — Expect 1-5 tokens/sec, not GPU speeds. Mitigate with streaming responses and 60-120s timeouts. Document expected latency.

2. **Memory Exhaustion from Context Window** — Start with `num_ctx: 2048` for 16GB RAM. Set `OLLAMA_MAX_LOADED_MODELS=1`. Monitor via `ollama ps`.

3. **Blocking Ollama Calls in Async Endpoints** — Use `AsyncClient` from ollama-python exclusively. Never use synchronous `ollama.chat()` in async handlers.

4. **Ollama Service Not Running** — Verify connection at startup. Document startup sequence. Check model exists before first inference.

5. **Streaming Response Handling** — Use FastAPI `StreamingResponse` with `text/event-stream` content type. Handle client disconnects. Test with real HTTP clients.

## Implications for Roadmap

Based on research, suggested phase structure:

### Phase 1: Foundation & Environment
**Rationale:** Establish baseline performance benchmarks and configuration before building features. The codebase exists but needs validation on target hardware.
**Delivers:** Verified Ollama connectivity, documented baseline metrics, centralized configuration
**Addresses:** Health check (done), model listing (done), configuration management
**Avoids:** CPU performance expectations mismatch, Ollama service not running, timeout mismatches
**Effort:** Low

### Phase 2: Complete Table Stakes
**Rationale:** Users expect streaming — it's the single most important missing feature. System prompts are a quick win that enables coding personas.
**Delivers:** Streaming text generation, system prompt support, configurable timeouts
**Addresses:** Streaming (critical gap), system prompts, timeout configuration
**Avoids:** Streaming response handling failures, timeout mismatches
**Effort:** Medium (2-4 hours streaming, 30 min system prompts)

### Phase 3: Coding Differentiators
**Rationale:** After table stakes, add features that make this valuable for coding assistance specifically.
**Delivers:** JSON schema structured outputs, FIM code completion (suffix), chat endpoint
**Addresses:** Structured outputs, code completion, multi-turn conversations
**Uses:** Pydantic JSON schema export, Ollama suffix parameter, Ollama /api/chat
**Avoids:** Blocking async calls (use AsyncClient)
**Effort:** Medium-High (6-10 hours total)

### Phase 4: Production Hardening
**Rationale:** Cross-cutting concerns that improve reliability and debuggability.
**Delivers:** Improved error handling, structured logging, request metrics
**Addresses:** Error handling improvements, telemetry, documentation
**Avoids:** Missing error handling for Ollama ResponseError, logging gaps
**Effort:** Medium

### Phase 5: Advanced Features (v2)
**Rationale:** Defer high-complexity features until core is solid.
**Delivers:** Tool/function calling, embeddings, OpenAI compatibility
**Addresses:** Agentic workflows, RAG support, drop-in compatibility
**Note:** Each of these is a significant undertaking; scope carefully
**Effort:** High

### Phase Ordering Rationale

- **Foundation before features:** Validate baseline performance on CPU to set realistic expectations
- **Streaming before chat:** Streaming is simpler and a prerequisite pattern for chat streaming
- **System prompts early:** Quick win that enables testing coding personas
- **Structured outputs before chat:** JSON schema mastery needed for tool calling later
- **Chat before tools:** Tool calling requires solid chat foundation
- **Error handling can come later:** Current basic handling is sufficient for development

### Research Flags

Phases likely needing deeper research during planning:
- **Phase 3 (Chat Endpoint):** Multi-turn conversation patterns, context management strategies
- **Phase 5 (Tool Calling):** Complex request/response flow, tool definition schemas

Phases with standard patterns (skip research-phase):
- **Phase 1:** Configuration management with pydantic-settings is well-documented
- **Phase 2:** Streaming patterns are well-documented in both FastAPI and Ollama docs
- **Phase 4:** Standard logging/error handling patterns

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | All versions verified via official docs and PyPI |
| Features | HIGH | Based on official Ollama API docs and competitor analysis |
| Architecture | HIGH | Existing codebase validates patterns; official docs confirm |
| Pitfalls | HIGH | Ollama troubleshooting docs + GitHub issues confirm patterns |

**Overall confidence:** HIGH

### Gaps to Address

- **CPU inference speed validation:** Run actual benchmarks on target hardware before committing to UX patterns
- **Context window tuning:** 2048 is conservative; may be able to go higher with testing
- **Concurrent request behavior:** Test actual behavior with multiple simultaneous inference requests
- **Windows-specific quirks:** Long paths, environment variable propagation need validation

## Sources

### Primary (HIGH confidence)
- Ollama Official Docs: https://docs.ollama.com/ — API, troubleshooting, GPU docs
- Ollama GitHub API.md: https://github.com/ollama/ollama/blob/main/docs/api.md — Endpoint specifications
- Ollama Releases: https://github.com/ollama/ollama/releases — Version verification (v0.17.6)
- FastAPI Docs: https://fastapi.tiangolo.com/ — Async patterns, StreamingResponse
- Pydantic Docs: https://docs.pydantic.dev/ — JSON schema generation (v2.12.5)
- ollama-python: https://github.com/ollama/ollama-python — Official library (v0.6.1)

### Secondary (MEDIUM confidence)
- LocalAI Features: https://localai.io/features/ — Feature comparison
- LM Studio Docs: https://lmstudio.ai/docs — Alternative patterns
- Ollama GitHub Issues — Windows/CPU-specific user reports

### Tertiary (needs validation)
- CPU inference speeds (1-5 tokens/sec) — Needs benchmark on target hardware
- Memory estimates (~1GB per 2048 context) — Needs validation via `ollama ps`

---
*Research completed: March 4, 2026*
*Ready for roadmap: yes*
