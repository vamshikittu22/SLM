# Domain Pitfalls

**Domain:** Local SLM API (FastAPI + Ollama on Windows 11, CPU-only)
**Researched:** 2026-03-04
**Confidence:** HIGH (Official Ollama docs, FastAPI docs, GitHub issues)

## Critical Pitfalls

Mistakes that cause rewrites, major issues, or complete project failure.

### Pitfall 1: CPU-Only Performance Expectations Mismatch

**What goes wrong:** Developers expect GPU-like inference speeds on CPU-only systems. With 16GB RAM and no GPU, even a 3B model like qwen2.5-coder:3b will generate ~1-5 tokens/second vs 30-100+ tokens/second on GPU.

**Why it happens:** 
- Documentation and demos typically showcase GPU performance
- Model cards don't emphasize CPU inference speeds
- First-time users don't understand the 10-50x performance gap

**Consequences:** 
- API timeouts on default settings
- User-facing apps feel broken/unresponsive
- Project deemed "not viable" when it's actually working correctly

**Prevention:**
1. Set realistic benchmarks BEFORE building features (Phase: Environment Setup)
2. Use `OLLAMA_LLM_LIBRARY=cpu_avx2` explicitly for best CPU performance
3. Configure generous timeouts: 60-120 seconds for generation endpoints
4. Implement streaming responses from day one — never batch for user-facing endpoints
5. Document expected latency: "First token: 2-5s, Generation: ~3 tokens/second"

**Detection (Warning Signs):**
- Requests timing out at default 30s
- "Model response took too long" errors
- Benchmarks not meeting GitHub README claims

**Phase to Address:** Environment Setup / Benchmarking (Phase 1)

---

### Pitfall 2: Memory Exhaustion from Context Window Misconfiguration

**What goes wrong:** Default 4096 token context with 16GB RAM works, but developers often increase `num_ctx` to 8K-32K without understanding memory implications, causing system crashes or OOM kills.

**Why it happens:**
- qwen2.5-coder:3b advertises 32K context window capability
- Developers want "more context = better results"
- Memory usage scales non-linearly with context size

**Consequences:**
- System becomes unresponsive
- Ollama server crashes silently
- Windows may kill processes without clear error messages
- Corrupted model states requiring restart

**Prevention:**
1. Start with `num_ctx: 2048` for 16GB RAM systems (Phase: Configuration)
2. Monitor memory during load: `ollama ps` shows model memory usage
3. Set `OLLAMA_MAX_LOADED_MODELS=1` to prevent multiple model loading
4. Configure Windows pagefile appropriately (1.5x RAM minimum)
5. Calculate: ~1.9GB base model + ~1GB per 2048 context tokens

**Detection (Warning Signs):**
- System slowdown during inference
- "model runner has unexpectedly stopped" in Ollama logs
- Windows Task Manager showing >90% memory usage
- Server.log errors in `%LOCALAPPDATA%\Ollama\server.log`

**Phase to Address:** Ollama Configuration (Phase 1-2)

---

### Pitfall 3: Blocking Ollama Calls in Async FastAPI Endpoints

**What goes wrong:** Using synchronous `ollama.chat()` in async FastAPI endpoints blocks the entire event loop, causing all concurrent requests to queue behind a single slow inference.

**Why it happens:**
- ollama-python library has both sync and async clients
- FastAPI async syntax (`async def`) doesn't automatically make blocking calls non-blocking
- Examples often show simple sync patterns

**Consequences:**
- 1 request blocks all other requests
- Apparent "server hang" during inference
- Concurrent users experience compound latency
- Health check endpoints become unresponsive

**Prevention:**
1. Use `AsyncClient` from ollama-python for ALL Ollama calls (Phase: API Implementation)
2. Structure endpoints correctly:
```python
from ollama import AsyncClient

@app.post("/generate")
async def generate(prompt: str):
    client = AsyncClient()
    response = await client.chat(model='qwen2.5-coder:3b', messages=[...])
    return response
```
3. Use `run_in_executor` for any unavoidable sync operations
4. Test concurrent request handling early

**Detection (Warning Signs):**
- Single slow request blocks health checks
- Response times multiply with concurrent users
- FastAPI logs show request queuing

**Phase to Address:** API Implementation (Phase 3)

---

### Pitfall 4: Ollama Service Not Running or Port Conflicts

**What goes wrong:** API calls fail silently or with cryptic errors because Ollama service isn't running, is bound to wrong interface, or port 11434 is occupied.

**Why it happens:**
- Ollama on Windows runs as background app, not auto-starting service
- Default binds to 127.0.0.1 only (not accessible from Docker/WSL)
- No startup verification in most project templates

**Consequences:**
- ConnectionRefusedError at runtime
- Tests pass locally, fail in CI/deployment
- Hours debugging "wrong" components

**Prevention:**
1. Add health check in FastAPI startup (Phase: Environment Setup)
```python
@app.on_event("startup")
async def verify_ollama():
    try:
        response = await AsyncClient().list()
        logger.info(f"Ollama connected: {len(response['models'])} models")
    except Exception as e:
        logger.error(f"Ollama not available: {e}")
        raise RuntimeError("Ollama service required")
```
2. Verify model exists: `ollama list | grep qwen2.5-coder:3b`
3. Set `OLLAMA_HOST=0.0.0.0:11434` if exposing beyond localhost
4. Document startup sequence in README

**Detection (Warning Signs):**
- ConnectionRefusedError to localhost:11434
- "model not found" errors
- Empty response from `ollama list`

**Phase to Address:** Environment Setup (Phase 1)

---

### Pitfall 5: Streaming Response Handling Failures

**What goes wrong:** Streaming responses from Ollama work in terminal but fail when piped through FastAPI, causing partial responses, connection drops, or JSON parsing errors.

**Why it happens:**
- Server-Sent Events (SSE) have specific formatting requirements
- Ollama streams JSON chunks, not raw text
- FastAPI StreamingResponse needs proper content-type and generator handling

**Consequences:**
- Partial responses to clients
- "Unexpected end of JSON" errors
- Memory buildup from incomplete streams
- Client disconnects not detected server-side

**Prevention:**
1. Use FastAPI's `StreamingResponse` with correct content-type (Phase: API Implementation)
```python
from fastapi.responses import StreamingResponse

@app.post("/stream")
async def stream_response(prompt: str):
    async def generate():
        async for chunk in await AsyncClient().chat(
            model='qwen2.5-coder:3b',
            messages=[{'role': 'user', 'content': prompt}],
            stream=True
        ):
            yield f"data: {json.dumps(chunk)}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")
```
2. Handle client disconnects with try/except
3. Set appropriate timeouts for streaming connections
4. Test with actual HTTP clients, not just pytest

**Detection (Warning Signs):**
- Responses truncated mid-sentence
- Client-side JSON parse errors
- "Connection reset" in logs

**Phase to Address:** API Implementation (Phase 3)

---

## Moderate Pitfalls

Issues that cause significant rework or degraded functionality.

### Pitfall 1: Missing Model Pull Before First Use

**What goes wrong:** Application starts but fails on first inference because the model hasn't been downloaded.

**Prevention:**
1. Add model verification to startup script:
```bash
ollama pull qwen2.5-coder:3b
ollama list
```
2. Include model pull in setup documentation
3. Consider lazy-pull with explicit error message

**Phase to Address:** Environment Setup (Phase 1)

---

### Pitfall 2: Windows Path Issues with Venv and Ollama

**What goes wrong:** Virtual environment activation fails, or Ollama can't find models due to Windows path handling (spaces, unicode, long paths).

**Prevention:**
1. Create project in short path: `C:\dev\slm-api` not `C:\Users\kittu\Downloads\GIT\SLM`
2. Use forward slashes in Python code
3. Enable long paths in Windows if needed: `HKLM\SYSTEM\CurrentControlSet\Control\FileSystem\LongPathsEnabled`
4. Verify Ollama models path: `%HOMEPATH%\.ollama\models`

**Phase to Address:** Environment Setup (Phase 1)

---

### Pitfall 3: Timeout Configuration Mismatch

**What goes wrong:** Uvicorn, FastAPI, and HTTP clients all have different timeout defaults, causing inconsistent behavior.

**Prevention:**
1. Align timeouts across stack (Phase: Server Configuration)
   - Uvicorn: `--timeout-keep-alive 120`
   - FastAPI: Request timeout middleware
   - httpx (for Ollama): `timeout=120.0`
2. Document timeout assumptions
3. Use `keep_alive` parameter in Ollama API to manage model loading times

**Phase to Address:** Server Configuration (Phase 2)

---

### Pitfall 4: No Request Queuing Strategy

**What goes wrong:** Multiple concurrent inference requests overwhelm the single Ollama instance, causing 503 errors or queue overflow.

**Prevention:**
1. Set `OLLAMA_MAX_QUEUE=512` (default) but monitor
2. Implement FastAPI rate limiting for production
3. Return 429 (Too Many Requests) rather than queuing indefinitely
4. Consider `OLLAMA_NUM_PARALLEL=1` for CPU to prevent memory issues

**Phase to Address:** API Implementation (Phase 3)

---

### Pitfall 5: Ignoring Model Quantization for CPU

**What goes wrong:** Using default model quantization (Q4_K_M) when better options exist for CPU inference.

**Prevention:**
1. For 16GB RAM CPU-only: use Q4_K_M (default for qwen2.5-coder:3b)
2. Consider Q4_0 for faster inference at slight quality cost
3. Monitor with `ollama ps` to see actual memory usage
4. Test quality vs speed tradeoffs early

**Phase to Address:** Benchmarking (Phase 1)

---

## Minor Pitfalls

Issues that cause friction but are easily resolved.

### Pitfall 1: Not Using Environment Variables for Configuration

**What goes wrong:** Hardcoded URLs, model names, and settings make deployment difficult.

**Prevention:**
```python
import os
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5-coder:3b")
```

**Phase to Address:** API Implementation (Phase 3)

---

### Pitfall 2: Missing Error Handling for Ollama ResponseError

**What goes wrong:** Ollama-specific errors (model not found, context length exceeded) return generic 500 errors.

**Prevention:**
```python
from ollama import ResponseError

@app.exception_handler(ResponseError)
async def ollama_error_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.error, "type": "ollama_error"}
    )
```

**Phase to Address:** API Implementation (Phase 3)

---

### Pitfall 3: Logging Configuration Missing

**What goes wrong:** No visibility into inference times, token counts, or errors when debugging production issues.

**Prevention:**
1. Log every inference with timing
2. Include token count in responses
3. Configure Ollama debug logging: `OLLAMA_DEBUG=1`
4. Store logs: `%LOCALAPPDATA%\Ollama\server.log`

**Phase to Address:** Server Configuration (Phase 2)

---

### Pitfall 4: Testing with Mock Instead of Real Ollama

**What goes wrong:** Tests pass with mocked responses but fail with actual model because of timing, format, or capability differences.

**Prevention:**
1. Have at least one integration test against real Ollama
2. Use smaller prompts for test speed
3. Test streaming responses specifically
4. Mark slow tests with pytest markers

**Phase to Address:** Testing (Phase 4)

---

## Phase-Specific Warnings

| Phase | Topic | Likely Pitfall | Mitigation |
|-------|-------|----------------|------------|
| 1 | Environment Setup | Ollama not running | Verify connection at startup |
| 1 | Environment Setup | Model not pulled | `ollama pull` in setup script |
| 1 | Benchmarking | Unrealistic expectations | Document CPU inference speeds |
| 2 | Configuration | Memory exhaustion | Start with 2048 context |
| 2 | Configuration | Timeout mismatches | Align all timeout values |
| 3 | API Implementation | Sync blocking async | Use AsyncClient exclusively |
| 3 | API Implementation | Streaming failures | Test with real HTTP clients |
| 3 | API Implementation | No rate limiting | Add request queuing |
| 4 | Testing | Mock-only tests | Include integration tests |
| 4 | Testing | Timeout flakiness | Longer timeouts for CI |

---

## Windows 11 Specific Considerations

| Issue | Solution |
|-------|----------|
| Ollama app vs service | Use tray app; restart after config changes |
| Environment variables | Set via System Settings, restart Ollama app |
| Log locations | `%LOCALAPPDATA%\Ollama\server.log` |
| Model storage | `%HOMEPATH%\.ollama\models` (~1.9GB for qwen2.5-coder:3b) |
| Terminal encoding | Use PowerShell 7+ or Windows Terminal |
| WSL interop | Set `OLLAMA_HOST=0.0.0.0:11434` for WSL access |

---

## Sources

- Ollama Official Docs: https://docs.ollama.com/troubleshooting (HIGH confidence)
- Ollama FAQ: https://docs.ollama.com/faq (HIGH confidence)
- Ollama GPU Docs: https://docs.ollama.com/gpu (HIGH confidence)
- Ollama Python Library: https://github.com/ollama/ollama-python (HIGH confidence)
- FastAPI Async Docs: https://fastapi.tiangolo.com/advanced/async-tests/ (HIGH confidence)
- qwen2.5-coder Model Info: https://ollama.com/library/qwen2.5-coder (HIGH confidence)
- GitHub Issues (Windows/CPU): https://github.com/ollama/ollama/issues (MEDIUM confidence - user reports)
