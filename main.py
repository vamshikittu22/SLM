"""Local SLM API Server — FastAPI application for interacting with Ollama models."""

import asyncio
import datetime
import json
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from models import (
    GenerateRequest,
    GenerateResponse,
    HealthResponse,
    ModelInfo,
    ModelsResponse,
    StructuredRequest,
    StructuredResponse,
)

OLLAMA_BASE_URL = "http://localhost:11434"
RESULTS_FILE = Path(__file__).parent / "benchmark_results.json"
HISTORY_FILE = Path(__file__).parent / "benchmark_history.json"

# Shared httpx client
http_client: httpx.AsyncClient | None = None

# Benchmark run state
benchmark_status = {
    "running": False, "model": None, "progress": 0, "total": 0,
    "models_queue": [], "current_model_index": 0, "total_models": 0,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage the httpx client lifecycle."""
    global http_client
    http_client = httpx.AsyncClient(base_url=OLLAMA_BASE_URL, timeout=120.0)
    yield
    await http_client.aclose()


app = FastAPI(
    title="Local SLM API",
    description="A local API server for interacting with Small Language Models via Ollama",
    version="1.0.0",
    lifespan=lifespan,
)


# ── Core Endpoints ───────────────────────────────────────────

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Check if the server and Ollama are healthy."""
    models_available = []
    ollama_connected = False
    try:
        resp = await http_client.get("/api/tags")
        resp.raise_for_status()
        data = resp.json()
        models_available = [m["name"] for m in data.get("models", [])]
        ollama_connected = True
    except Exception:
        pass

    return HealthResponse(
        status="ok" if ollama_connected else "degraded",
        ollama_connected=ollama_connected,
        ollama_url=OLLAMA_BASE_URL,
        models_available=models_available,
    )


@app.get("/models", response_model=ModelsResponse)
async def list_models():
    """List all available Ollama models."""
    try:
        resp = await http_client.get("/api/tags")
        resp.raise_for_status()
        data = resp.json()
        models = [
            ModelInfo(
                name=m["name"],
                size=m.get("size"),
                modified_at=m.get("modified_at"),
            )
            for m in data.get("models", [])
        ]
        return ModelsResponse(models=models)
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"Failed to connect to Ollama: {e}")


@app.post("/generate", response_model=GenerateResponse)
async def generate(request: GenerateRequest):
    """Generate text from a prompt using the specified model."""
    payload = {
        "model": request.model,
        "prompt": request.prompt,
        "stream": False,
        "options": {
            "temperature": request.temperature,
        },
    }
    if request.max_tokens is not None:
        payload["options"]["num_predict"] = request.max_tokens

    try:
        start = time.perf_counter()
        resp = await http_client.post("/api/generate", json=payload)
        resp.raise_for_status()
        elapsed_ms = (time.perf_counter() - start) * 1000
        data = resp.json()

        tokens_generated = data.get("eval_count", 0)
        eval_duration_ns = data.get("eval_duration", 1)
        tokens_per_sec = (tokens_generated / (eval_duration_ns / 1e9)) if eval_duration_ns else 0

        return GenerateResponse(
            model=request.model,
            prompt=request.prompt,
            response=data.get("response", ""),
            total_duration_ms=round(elapsed_ms, 2),
            tokens_generated=tokens_generated,
            tokens_per_second=round(tokens_per_sec, 2),
        )
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"Ollama request failed: {e}")


@app.post("/generate/structured", response_model=StructuredResponse)
async def generate_structured(request: StructuredRequest):
    """Generate structured (JSON) output from a prompt."""
    payload = {
        "model": request.model,
        "prompt": request.prompt + "\n\nRespond ONLY with valid JSON.",
        "stream": False,
        "format": "json",
    }

    try:
        start = time.perf_counter()
        resp = await http_client.post("/api/generate", json=payload)
        resp.raise_for_status()
        elapsed_ms = (time.perf_counter() - start) * 1000
        data = resp.json()

        raw_response = data.get("response", "{}")
        try:
            parsed = json.loads(raw_response)
        except json.JSONDecodeError:
            parsed = raw_response

        return StructuredResponse(
            model=request.model,
            prompt=request.prompt,
            response=parsed,
            total_duration_ms=round(elapsed_ms, 2),
        )
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"Ollama request failed: {e}")


# ── Multi-Model Compare (Playground) ────────────────────────

@app.post("/generate/compare")
async def generate_compare(
    prompt: str,
    models: str,
    temperature: float = 0.7,
    max_tokens: int = 512,
    mode: str = "text",
):
    """Send the same prompt to multiple models and return all responses."""
    model_list = [m.strip() for m in models.split(",") if m.strip()]
    if not model_list:
        raise HTTPException(status_code=400, detail="No models specified")

    async def _call_model(model_name: str):
        endpoint_path = "/api/generate"
        payload = {
            "model": model_name,
            "prompt": prompt + ("\n\nRespond ONLY with valid JSON." if mode == "json" else ""),
            "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        }
        if mode == "json":
            payload["format"] = "json"
        try:
            start = time.perf_counter()
            async with httpx.AsyncClient(base_url=OLLAMA_BASE_URL, timeout=300.0) as c:
                resp = await c.post(endpoint_path, json=payload)
                resp.raise_for_status()
            elapsed_ms = (time.perf_counter() - start) * 1000
            data = resp.json()
            tokens = data.get("eval_count", 0)
            eval_ns = data.get("eval_duration", 1)
            tps = (tokens / (eval_ns / 1e9)) if eval_ns else 0
            response_text = data.get("response", "")
            if mode == "json":
                try:
                    response_text = json.loads(response_text)
                except json.JSONDecodeError:
                    pass
            return {
                "model": model_name,
                "response": response_text,
                "total_duration_ms": round(elapsed_ms, 2),
                "tokens_generated": tokens,
                "tokens_per_second": round(tps, 2),
                "status": "success",
            }
        except Exception as e:
            return {
                "model": model_name,
                "response": f"Error: {e}",
                "total_duration_ms": 0,
                "tokens_generated": 0,
                "tokens_per_second": 0,
                "status": f"error: {e}",
            }

    # Run models sequentially (they share GPU/CPU, parallel would be slower)
    results = []
    for m in model_list:
        r = await _call_model(m)
        results.append(r)

    return {"prompt": prompt, "mode": mode, "results": results}


# ── Benchmark API ────────────────────────────────────────────

def _load_results() -> dict:
    try:
        with open(RESULTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _save_results(data: dict):
    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _load_history() -> list:
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _save_history(history: list):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


@app.get("/api/benchmark")
async def get_benchmark_results(model: str | None = None):
    """Return benchmark results as JSON. Optionally filter by model."""
    data = _load_results()
    if not data:
        raise HTTPException(status_code=404, detail="No benchmark results found. Run a benchmark first.")
    if model:
        if model not in data:
            raise HTTPException(status_code=404, detail=f"No results for model '{model}'.")
        return data[model]
    return data


@app.get("/api/benchmark/history")
async def get_benchmark_history(model: str | None = None):
    """Return all past benchmark runs. Optionally filter by model."""
    history = _load_history()
    if model:
        history = [h for h in history if h.get("model") == model]
    return history


@app.get("/api/benchmark/status")
async def get_benchmark_status():
    """Check if a benchmark is currently running."""
    return benchmark_status


PROMPTS = [
    "Write a Python function to check if a number is prime.",
    "Explain the difference between a list and a tuple in Python.",
    "Write a JavaScript function to reverse a string.",
    "What is a REST API? Explain briefly.",
    "Write a SQL query to find duplicate emails in a users table.",
    "Explain what a closure is in JavaScript with an example.",
    "Write a Python class for a simple stack data structure.",
    "What is the difference between HTTP GET and POST?",
    "Write a bash script to count the number of files in a directory.",
    "Explain the concept of recursion with a simple example.",
]


async def _run_benchmark_async(model: str):
    """Run benchmark in the background for a single model."""
    global benchmark_status
    benchmark_status.update({"running": True, "model": model, "progress": 0, "total": len(PROMPTS)})
    all_results = _load_results()
    results = []

    async with httpx.AsyncClient(base_url=OLLAMA_BASE_URL, timeout=300.0) as client:
        for i, prompt in enumerate(PROMPTS, 1):
            benchmark_status["progress"] = i
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {"num_predict": 256},
            }
            try:
                start = time.perf_counter()
                resp = await client.post("/api/generate", json=payload)
                resp.raise_for_status()
                elapsed = time.perf_counter() - start
                data = resp.json()
                tokens = data.get("eval_count", 0)
                eval_ns = data.get("eval_duration", 1)
                tps = (tokens / (eval_ns / 1e9)) if eval_ns else 0
                results.append({
                    "prompt_num": i,
                    "prompt": prompt,
                    "response": data.get("response", ""),
                    "tokens_generated": tokens,
                    "latency_sec": round(elapsed, 2),
                    "tokens_per_sec": round(tps, 2),
                    "status": "success",
                })
            except Exception as e:
                results.append({
                    "prompt_num": i,
                    "prompt": prompt,
                    "response": "",
                    "tokens_generated": 0,
                    "latency_sec": 0,
                    "tokens_per_sec": 0,
                    "status": f"error: {e}",
                })

    successes = [r for r in results if r["status"] == "success"]
    total = len(results)
    sr = (len(successes) / total * 100) if total else 0
    avg_tps = sum(r["tokens_per_sec"] for r in successes) / len(successes) if successes else 0
    avg_lat = sum(r["latency_sec"] for r in successes) / len(successes) if successes else 0
    tot_tok = sum(r["tokens_generated"] for r in successes)

    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    run_entry = {
        "model": model,
        "timestamp": ts,
        "results": results,
        "summary": {
            "total_prompts": total,
            "successful": len(successes),
            "success_rate": round(sr, 1),
            "avg_tokens_per_sec": round(avg_tps, 2),
            "avg_latency_sec": round(avg_lat, 2),
            "total_tokens_generated": tot_tok,
        },
    }

    # Save as latest result (overwrites per model)
    all_results[model] = run_entry
    _save_results(all_results)

    # Append to history (keeps every run ever)
    history = _load_history()
    history_entry = {
        "run_id": str(uuid.uuid4())[:8],
        "model": model,
        "timestamp": ts,
        "summary": run_entry["summary"],
        "results": results,
    }
    history.append(history_entry)
    _save_history(history)

    return run_entry


async def _run_comparison_async(model_list: list[str]):
    """Run benchmarks for multiple models sequentially."""
    global benchmark_status
    benchmark_status.update({
        "running": True,
        "models_queue": model_list,
        "current_model_index": 0,
        "total_models": len(model_list),
        "model": model_list[0],
        "progress": 0,
        "total": len(PROMPTS),
    })

    for idx, model in enumerate(model_list):
        benchmark_status.update({
            "current_model_index": idx,
            "model": model,
            "progress": 0,
        })
        await _run_benchmark_async(model)

    benchmark_status.update({
        "running": False, "model": None, "progress": 0, "total": 0,
        "models_queue": [], "current_model_index": 0, "total_models": 0,
    })


@app.post("/api/benchmark/run")
async def run_benchmark(model: str = "qwen2.5-coder:3b"):
    """Start a benchmark run for the given model (runs in background)."""
    if benchmark_status["running"]:
        raise HTTPException(status_code=409, detail=f"Benchmark already running for {benchmark_status['model']}")
    asyncio.create_task(_run_benchmark_async(model))
    return {"status": "started", "model": model, "total_prompts": len(PROMPTS)}


@app.post("/api/benchmark/compare")
async def run_comparison(models: str):
    """Start benchmark comparison across multiple models (comma-separated)."""
    model_list = [m.strip() for m in models.split(",") if m.strip()]
    if len(model_list) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 models to compare. Separate with commas.")
    if benchmark_status["running"]:
        raise HTTPException(status_code=409, detail=f"Benchmark already running for {benchmark_status['model']}")
    asyncio.create_task(_run_comparison_async(model_list))
    return {
        "status": "started",
        "models": model_list,
        "total_prompts_per_model": len(PROMPTS),
        "total_models": len(model_list),
    }


# ── Pages ────────────────────────────────────────────────────

from pages import home_page, dashboard_page, playground_page, case_study_page


@app.get("/", response_class=HTMLResponse)
async def home():
    """Home page with navigation to all endpoints."""
    return home_page()


@app.get("/playground", response_class=HTMLResponse)
async def playground():
    """Interactive playground for text and structured generation."""
    return playground_page()


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """Serve the benchmark dashboard."""
    return dashboard_page()


@app.get("/case-study", response_class=HTMLResponse)
async def case_study():
    """Serve the case study explanation page."""
    return case_study_page()

