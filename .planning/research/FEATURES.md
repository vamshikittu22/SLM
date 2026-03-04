# Feature Landscape: Local SLM API

**Domain:** Local LLM/SLM API Server for Coding Assistance
**Researched:** March 4, 2026
**Confidence:** HIGH (based on official Ollama docs, LocalAI docs, LM Studio docs)

## Table Stakes

Features users **expect** from a local LLM API. Missing = product feels incomplete or unusable.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Health Check Endpoint** | DevOps/monitoring needs liveness probes | Low | Already implemented. Standard REST pattern. |
| **List Models** | Users need to discover what's available | Low | Already implemented. Essential for tooling integration. |
| **Text Generation (Non-streaming)** | Core functionality of any LLM API | Low | Already implemented. Foundation for all use cases. |
| **Streaming Text Generation** | Long responses need progressive display; all competitors support this | Medium | **Not yet implemented**. SSE/NDJSON standard. Ollama returns streamed JSON chunks. |
| **Temperature Control** | Basic inference parameter for creativity vs determinism | Low | Already implemented. Range 0.0-2.0 standard. |
| **Max Tokens Control** | Users need to limit output length and costs | Low | Already implemented as `max_tokens` → `num_predict`. |
| **JSON Mode** | Structured output without schema; basic machine-readable responses | Low | Partially implemented. Uses `format: "json"`. |
| **Error Handling** | Clear error messages for debugging | Low | Basic implementation exists. HTTP 502 for Ollama failures. |
| **Timeout Configuration** | Long-running inference needs configurable timeouts | Low | Hardcoded at 120s. Should be configurable. |
| **Model Selection Per-Request** | Different tasks need different models | Low | Already implemented via `model` field. |

## Differentiators

Features that set product apart for **coding assistance** use cases. Not expected, but highly valued.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Structured Outputs with JSON Schema** | Enforces exact output format; critical for tool integration and parsing | Medium | Current implementation uses basic JSON mode. Ollama supports full JSON schema in `format` field. Upgrade to schema-based generation. |
| **Code-Specific Prompting** | Fill-in-the-middle (FIM), code completion, suffix support | Medium | Ollama supports `suffix` parameter for code completion scenarios. Valuable for IDE integration. |
| **Chat/Conversation Endpoint** | Multi-turn conversations with context; coding assistants need follow-up questions | Medium | Not implemented. Ollama `/api/chat` supports messages array with history. |
| **System Prompt Support** | Define assistant behavior (e.g., "You are a Python expert") | Low | Not exposed. Ollama supports `system` parameter. Quick win for coding personas. |
| **OpenAI API Compatibility** | Drop-in replacement for existing tools using OpenAI SDK | High | Not implemented. Ollama provides this at `/v1/chat/completions`. Consider proxying or implementing subset. |
| **Tool/Function Calling** | Enable agentic workflows; LLM decides when to call external functions | High | Not implemented. Ollama supports `tools` parameter. Critical for advanced coding agents. |
| **Embeddings Generation** | Semantic search, RAG for codebase understanding | Medium | Not implemented. Ollama has `/api/embed` endpoint. Enables "chat with your code" features. |
| **Model Loading/Unloading Control** | Explicit memory management for resource-constrained machines | Low | Not implemented. Ollama supports `keep_alive` parameter and empty prompt to load/unload. |
| **Request Metrics/Telemetry** | Performance monitoring, usage tracking | Medium | Basic timing exists. Add tokens/sec, model stats, structured logging. |
| **Concurrent Request Handling** | Multiple users or parallel requests | Medium | FastAPI handles this naturally, but Ollama model loading is the bottleneck. Consider request queuing. |
| **Thinking/Reasoning Mode** | Chain-of-thought for complex coding problems | Low | Ollama supports `think` parameter for reasoning models. Easy to expose. |
| **Reproducible Outputs** | Same prompt → same response for testing | Low | Not implemented. Expose `seed` option from Ollama. |

## Anti-Features

Features to **explicitly NOT build**. Would add complexity without value for the target use case.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| **Image Generation** | Out of scope for coding assistant; complex infrastructure | Focus on text/code generation. If needed later, treat as separate service. |
| **Audio/TTS/Speech** | Irrelevant for coding use case | Skip entirely. |
| **Model Training/Fine-tuning** | Wrong level of abstraction; Ollama handles this | Point users to Ollama CLI for model management. |
| **Model Download/Pull** | Wrong level of abstraction; Ollama handles this | Provide docs on using `ollama pull`. Don't wrap. |
| **Multi-Modal Vision** | Out of scope for v1; coding is text-centric | Defer to future version if diagram/screenshot analysis needed. |
| **User Authentication** | Personal dev tool on localhost; adds friction | Skip for v1. Add if exposing to network later. |
| **Rate Limiting** | Personal tool; no abuse vector | Skip. Local resources are self-limiting. |
| **Web UI/Chat Interface** | Many excellent options exist (Open WebUI, LM Studio) | Focus on API. Let users choose their UI. |
| **Model Gallery/Discovery** | Ollama.com already provides this; don't duplicate | Link to Ollama model library in docs. |
| **Distributed Inference** | Personal tool won't need multi-node scaling | Out of scope. LocalAI handles this for enterprise. |

## Feature Dependencies

```
Text Generation (Non-streaming) 
  └─→ Streaming Text Generation (extends with SSE)
  └─→ Structured Outputs with JSON Schema (extends format parameter)
  └─→ Code Completion with Suffix (extends with suffix parameter)

Text Generation
  └─→ Chat/Conversation Endpoint (higher-level abstraction)
        └─→ Tool/Function Calling (requires chat context)

Health Check
  └─→ Model Info Endpoint (already exists)
        └─→ Model Loading Control (extends with keep_alive)

Independent:
  - Embeddings Generation (separate endpoint, no dependencies)
  - System Prompt Support (parameter addition, no dependencies)
  - Reproducible Outputs (parameter addition, no dependencies)
  - Thinking Mode (parameter addition, no dependencies)
```

## MVP Recommendation

Based on analysis, the **current implementation covers MVP basics** but is missing critical table stakes:

**Priority 1 - Complete Table Stakes:**
1. **Streaming Text Generation** — Users expect this; long responses freeze without it
2. **System Prompt Support** — Quick win; essential for coding persona

**Priority 2 - Key Differentiators for Coding:**
3. **JSON Schema Structured Outputs** — Upgrade from basic JSON mode; tool integration
4. **Code Completion with Suffix (FIM)** — IDE integration for code completion
5. **Chat/Conversation Endpoint** — Multi-turn coding discussions

**Defer:**
- Tool/Function Calling: High complexity, defer until chat is solid
- OpenAI Compatibility: Nice-to-have but adds maintenance burden
- Embeddings: Useful but separate use case (RAG)

## Complexity Assessment

| Feature | Complexity | Effort Estimate | Risk |
|---------|------------|-----------------|------|
| Streaming | Medium | 2-4 hours | Low — well-documented Ollama API |
| System Prompt | Low | 30 min | None — parameter passthrough |
| JSON Schema Outputs | Medium | 1-2 hours | Low — Ollama handles schema validation |
| Code Completion (suffix) | Medium | 1-2 hours | Low — parameter passthrough |
| Chat Endpoint | Medium | 3-4 hours | Low — well-documented pattern |
| Tool Calling | High | 8-12 hours | Medium — complex request/response flow |
| Embeddings | Medium | 2-3 hours | Low — separate endpoint |
| OpenAI Compatibility | High | 8-16 hours | Medium — must maintain compatibility |

## Coding Assistance Specific Features

For the target use case (coding assistance), these features provide the most value:

1. **Code-Aware Prompting**
   - System prompts like "You are an expert Python developer"
   - Context about current file, project structure
   - FIM for autocomplete scenarios

2. **Deterministic Outputs**
   - Seed parameter for reproducible test fixtures
   - Low temperature (0.0-0.3) for code generation

3. **Structured Code Responses**
   - JSON schema for structured responses (function extraction, code analysis)
   - Consistent output format for parsing

4. **Multi-Turn Context**
   - Chat endpoint for iterative refinement
   - "Fix the bug in the code you just generated"

## Sources

**HIGH Confidence (Official Documentation):**
- Ollama API Documentation: https://docs.ollama.com/api (verified March 2026)
- Ollama GitHub API.md: https://github.com/ollama/ollama/blob/main/docs/api.md
- Ollama Blog - Structured Outputs: https://ollama.com/blog/structured-outputs (Dec 2024)
- Ollama Blog - Tool Support: https://ollama.com/blog/tool-support (Jul 2024)

**MEDIUM Confidence (Competitor Analysis):**
- LocalAI Features: https://localai.io/features/ — comprehensive feature set for comparison
- LM Studio Docs: https://lmstudio.ai/docs — desktop-focused but similar API patterns

**Ecosystem Context:**
- OpenAI API Reference (de facto standard): https://platform.openai.com/docs/api-reference
- Anthropic Messages API: Supported by LocalAI, emerging alternative format
