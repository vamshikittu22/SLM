# Architecture Patterns: Local SLM API

**Domain:** Local Small Language Model API Server
**Researched:** 2026-03-04
**Confidence:** HIGH (based on official Ollama docs, FastAPI docs, and existing codebase analysis)

## Recommended Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                                 │
│  (curl, Python clients, benchmark.py, dev tools, IDE integrations)  │
└─────────────────────────────┬───────────────────────────────────────┘
                              │ HTTP/JSON
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       API LAYER (FastAPI)                            │
│  ┌────────────┐ ┌────────────┐ ┌────────────────┐ ┌─────────────┐   │
│  │  /health   │ │  /models   │ │   /generate    │ │/generate/   │   │
│  │            │ │            │ │                │ │ structured  │   │
│  └────────────┘ └────────────┘ └────────────────┘ └─────────────┘   │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    REQUEST/RESPONSE MODELS                    │   │
│  │  (Pydantic: validation, serialization, JSON schema export)   │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────┬───────────────────────────────────────┘
                              │ Async HTTP (httpx)
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     INFERENCE LAYER (Ollama)                         │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │  /api/tags    │  /api/generate  │  /api/chat  │  /v1/chat/*   │ │
│  │  (list)       │  (completion)    │  (messages) │  (OpenAI)    │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    MODEL RUNNER (llama.cpp)                   │   │
│  │      qwen2.5-coder:3b  │  GPU/CPU inference  │  KV cache     │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

### Component Boundaries

| Component | Responsibility | Communicates With |
|-----------|---------------|-------------------|
| **API Layer (FastAPI)** | HTTP routing, request validation, response serialization, error handling | Clients (inbound), Ollama (outbound via httpx) |
| **Request/Response Models (Pydantic)** | Input validation, type coercion, JSON schema generation for docs | Used by API Layer |
| **HTTP Client (httpx)** | Async HTTP to Ollama, connection pooling, timeout handling | Ollama server |
| **Ollama Server** | Model management, inference orchestration, response streaming | Model Runner (internal) |
| **Model Runner (llama.cpp)** | Actual token generation, memory management, GPU/CPU dispatch | Loaded model weights |
| **Benchmark Script** | Performance testing, metrics collection, CSV output | API Layer (direct to Ollama currently) |

### Data Flow

#### Standard Generation Request

```
1. Client → POST /generate with JSON body
2. FastAPI validates request via Pydantic (GenerateRequest)
3. main.py builds Ollama payload, adds options
4. httpx.AsyncClient sends POST to Ollama /api/generate
5. Ollama loads model (if not cached), runs inference
6. Ollama returns JSON with response + timing metadata
7. main.py extracts metrics (tokens, duration, tps)
8. FastAPI serializes GenerateResponse, returns to client
```

#### Structured Output Request

```
1. Client → POST /generate/structured with JSON body
2. FastAPI validates request via Pydantic (StructuredRequest)
3. main.py appends "Respond ONLY with valid JSON" to prompt
4. main.py sets format: "json" in Ollama payload
5. Ollama constrains output to valid JSON
6. main.py parses response JSON, handles decode errors
7. FastAPI returns StructuredResponse with parsed dict or raw string
```

#### Health Check Flow

```
1. Client → GET /health
2. main.py queries Ollama /api/tags
3. Extracts model names from response
4. Returns status: "ok" or "degraded" based on connection
```

## Patterns to Follow

### Pattern 1: Lifespan-Managed HTTP Client

**What:** Use FastAPI's `@asynccontextmanager` lifespan to manage the httpx client lifecycle.

**When:** Any service that makes outbound HTTP calls and needs connection pooling.

**Why:** Avoids creating new connections per request, properly closes connections on shutdown.

**Example (already in codebase):**
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    global http_client
    http_client = httpx.AsyncClient(base_url=OLLAMA_BASE_URL, timeout=120.0)
    yield
    await http_client.aclose()

app = FastAPI(lifespan=lifespan)
```

### Pattern 2: Typed Request/Response Models

**What:** Define all API inputs/outputs as Pydantic BaseModel classes with Field() annotations.

**When:** Every endpoint that accepts or returns JSON.

**Why:** Automatic validation, auto-generated OpenAPI docs, clear contracts, IDE autocomplete.

**Example (from codebase):**
```python
class GenerateRequest(BaseModel):
    prompt: str = Field(..., description="The prompt to send to the model")
    model: str = Field(default="qwen2.5-coder:3b", description="The model to use")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=None)
```

### Pattern 3: JSON Schema for Structured Outputs

**What:** Pass JSON schema to Ollama's `format` parameter for structured generation.

**When:** You need the model to output data matching a specific schema (not just "any valid JSON").

**Why:** Ollama 0.5+ supports JSON schema constraints, ensuring model output matches your Pydantic models.

**Example:**
```python
# Current approach (simple json mode)
payload = {"format": "json"}

# Enhanced approach (schema-constrained)
from pydantic import BaseModel

class CodeReview(BaseModel):
    issues: list[str]
    suggestions: list[str]
    score: int

payload = {"format": CodeReview.model_json_schema()}
```

### Pattern 4: Graceful Degradation

**What:** Services continue with reduced functionality when dependencies fail.

**When:** Health checks, optional features, non-critical integrations.

**Why:** Better user experience than hard failures.

**Example (from codebase):**
```python
@app.get("/health")
async def health_check():
    try:
        resp = await http_client.get("/api/tags")
        # ... extract models
        ollama_connected = True
    except Exception:
        ollama_connected = False  # Degraded, not crashed
    
    return HealthResponse(
        status="ok" if ollama_connected else "degraded",
        ollama_connected=ollama_connected,
    )
```

### Pattern 5: Centralized Configuration

**What:** Define constants (URLs, defaults, timeouts) in one place.

**When:** Values used across multiple files or likely to change per environment.

**Why:** Single source of truth, easier environment-specific overrides.

**Example:**
```python
# config.py (recommended future pattern)
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    ollama_base_url: str = "http://localhost:11434"
    default_model: str = "qwen2.5-coder:3b"
    request_timeout: float = 120.0
    
    class Config:
        env_prefix = "SLM_"  # SLM_OLLAMA_BASE_URL, etc.
```

## Anti-Patterns to Avoid

### Anti-Pattern 1: Synchronous HTTP in Async Endpoints

**What:** Using `requests` or synchronous httpx calls inside `async def` handlers.

**Why bad:** Blocks the event loop, destroys concurrency benefits, can starve other requests.

**Instead:** Use `httpx.AsyncClient` for all outbound HTTP in async handlers.

### Anti-Pattern 2: Per-Request Client Creation

**What:** Creating a new `httpx.AsyncClient()` inside each request handler.

**Why bad:** Connection overhead, no connection reuse, resource leaks if not properly closed.

**Instead:** Create client in lifespan, reuse via module-level variable or dependency injection.

### Anti-Pattern 3: Unvalidated Ollama Responses

**What:** Directly returning `resp.json()` without validation.

**Why bad:** Ollama's response format may change, missing fields cause KeyError, no type safety.

**Instead:** Parse Ollama responses into intermediate dataclasses/TypedDicts before building response models.

### Anti-Pattern 4: Hardcoded Model Names in Multiple Places

**What:** `"qwen2.5-coder:3b"` appears in main.py, models.py, benchmark.py.

**Why bad:** Changing default model requires edits in multiple files, easy to miss one.

**Instead:** Define once in config, import everywhere.

### Anti-Pattern 5: Catching Generic Exceptions

**What:** `except Exception:` without logging or specific handling.

**Why bad:** Hides bugs, makes debugging difficult, can swallow unexpected errors.

**Instead:** Catch specific exceptions (`httpx.HTTPError`, `json.JSONDecodeError`), log unexpected ones.

## Scalability Considerations

| Concern | Personal Dev (Now) | 10 Concurrent Users | Production Scale |
|---------|-------------------|---------------------|------------------|
| **Concurrency** | Single uvicorn worker | Still single worker (async handles well) | Multiple workers + load balancer |
| **Model Loading** | Cold start acceptable | Use `keep_alive` to keep model hot | Dedicated model server, prewarming |
| **Memory (16GB)** | 3B model fits comfortably | Same, Ollama handles caching | GPU server, larger models |
| **Request Timeouts** | 120s generous | May need per-endpoint tuning | Queue long requests, webhooks |
| **Monitoring** | print statements | Structured logging (loguru/structlog) | Prometheus metrics, distributed tracing |

## Build Order (Dependencies)

Based on component dependencies, recommended implementation order:

```
Phase 1: Foundation
├── Pydantic models (models.py) — No dependencies
├── FastAPI app shell (main.py) — Depends on models
└── Health endpoint — Tests Ollama connectivity

Phase 2: Core Features  
├── /models endpoint — Simple Ollama query
├── /generate endpoint — Core generation
└── /generate/structured — Adds JSON constraints

Phase 3: Enhancement
├── Configuration management — Can refactor existing
├── Streaming support — Adds complexity to generate
├── Schema-based structured output — Enhances existing
└── benchmark.py — Can be built anytime, uses existing endpoints

Phase 4: Production-Ready
├── Error handling improvements — Cross-cutting
├── Logging/monitoring — Cross-cutting
├── OpenAI-compatible endpoints (optional) — New routes
└── Documentation — After APIs stable
```

### Build Order Implications

1. **Models First:** Pydantic models define contracts. Build these before endpoints.
2. **Health Before Generate:** Validates Ollama connectivity works before complex features.
3. **Basic Before Structured:** `/generate` is simpler; `/generate/structured` builds on it.
4. **Config Late:** Refactoring to centralized config can happen after core features work.
5. **Streaming Optional:** Significant complexity; defer unless specifically needed.

## Sources

- **Ollama API Documentation:** https://github.com/ollama/ollama/blob/main/docs/api.md (HIGH confidence)
- **Ollama OpenAI Compatibility:** https://ollama.com/blog/openai-compatibility (HIGH confidence)
- **FastAPI Async Documentation:** https://fastapi.tiangolo.com/async/ (HIGH confidence)
- **Pydantic JSON Schema:** https://docs.pydantic.dev/latest/concepts/json_schema/ (HIGH confidence)
- **Existing Codebase Analysis:** main.py, models.py, benchmark.py (HIGH confidence — direct observation)

## Confidence Assessment

| Area | Level | Rationale |
|------|-------|-----------|
| Component Structure | HIGH | Based on existing working codebase + official docs |
| Ollama Integration | HIGH | Verified against Ollama API docs, matches codebase |
| FastAPI Patterns | HIGH | Official FastAPI docs, well-established patterns |
| Build Order | MEDIUM | Logical inference from dependencies, some flexibility |
| Scaling Considerations | MEDIUM | General best practices, not production-tested for this specific system |
