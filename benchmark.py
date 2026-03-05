"""Benchmark script for the Local SLM via Ollama API."""

import json
import sys
import time
import httpx

OLLAMA_URL = "http://localhost:11434/api/generate"
RESULTS_FILE = "benchmark_results.json"
DEFAULT_MODEL = "qwen2.5-coder:3b"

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


def load_results() -> dict:
    """Load existing results from JSON file."""
    try:
        with open(RESULTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_results(data: dict):
    """Save results to JSON file."""
    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def run_benchmark(model: str = DEFAULT_MODEL):
    """Run all benchmark prompts for a given model and save results."""
    all_results = load_results()
    results = []

    print(f"{'='*60}")
    print(f"  Local SLM Benchmark")
    print(f"  Model: {model}")
    print(f"  Running {len(PROMPTS)} prompts...")
    print(f"{'='*60}\n")

    with httpx.Client(timeout=300.0) as client:
        for i, prompt in enumerate(PROMPTS, 1):
            print(f"[{i}/{len(PROMPTS)}] {prompt[:60]}...")

            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {"num_predict": 256},
            }

            try:
                start = time.perf_counter()
                resp = client.post(OLLAMA_URL, json=payload)
                resp.raise_for_status()
                elapsed = time.perf_counter() - start
                data = resp.json()

                tokens = data.get("eval_count", 0)
                eval_ns = data.get("eval_duration", 1)
                tps = (tokens / (eval_ns / 1e9)) if eval_ns else 0
                response_text = data.get("response", "")

                result = {
                    "prompt_num": i,
                    "prompt": prompt,
                    "response": response_text,
                    "tokens_generated": tokens,
                    "latency_sec": round(elapsed, 2),
                    "tokens_per_sec": round(tps, 2),
                    "status": "success",
                }
                print(f"   ✓ {tokens} tokens in {elapsed:.2f}s ({tps:.1f} tok/s)\n")

            except Exception as e:
                result = {
                    "prompt_num": i,
                    "prompt": prompt,
                    "response": "",
                    "tokens_generated": 0,
                    "latency_sec": 0,
                    "tokens_per_sec": 0,
                    "status": f"error: {e}",
                }
                print(f"   ✗ Error: {e}\n")

            results.append(result)

    # Store under model key
    successes = [r for r in results if r["status"] == "success"]
    total = len(results)
    success_rate = (len(successes) / total) * 100 if total else 0
    avg_tps = sum(r["tokens_per_sec"] for r in successes) / len(successes) if successes else 0
    avg_latency = sum(r["latency_sec"] for r in successes) / len(successes) if successes else 0
    total_tokens = sum(r["tokens_generated"] for r in successes)

    all_results[model] = {
        "model": model,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "results": results,
        "summary": {
            "total_prompts": total,
            "successful": len(successes),
            "success_rate": round(success_rate, 1),
            "avg_tokens_per_sec": round(avg_tps, 2),
            "avg_latency_sec": round(avg_latency, 2),
            "total_tokens_generated": total_tokens,
        },
    }
    save_results(all_results)

    print(f"{'='*60}")
    print(f"  BENCHMARK RESULTS — {model}")
    print(f"{'='*60}")
    print(f"  Prompts run:         {total}")
    print(f"  Successful:          {len(successes)}")
    print(f"  Success rate:        {success_rate:.0f}%")
    print(f"  Avg tokens/sec:      {avg_tps:.2f}")
    print(f"  Avg latency:         {avg_latency:.2f}s")
    print(f"  Results saved to:    {RESULTS_FILE}")
    print(f"{'='*60}")


if __name__ == "__main__":
    model = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODEL
    run_benchmark(model)
