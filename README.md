# 🧠 Local SLM API

A lightweight **FastAPI server** for running and benchmarking **Small Language Models (SLMs)** locally via [Ollama](https://ollama.ai) — with a built-in interactive playground, real-time benchmark dashboard, and multi-model comparison.

---

## ✨ Features

- 🚀 **Text & Structured Generation** — POST prompts and receive text or JSON responses from any locally installed Ollama model
- ⚔️ **Multi-Model Comparison** — Send the same prompt to multiple models simultaneously and compare speed, tokens, and quality
- 📊 **Benchmark Dashboard** — Run standardized coding/CS prompts across models and track performance metrics (latency, tok/s, success rate) over time
- 🕓 **Persistent History** — Every benchmark run is logged with a unique ID for trend analysis
- 🌐 **Built-in Web UI** — Home, Playground, Dashboard, and Case Study pages served directly from FastAPI
- 🔒 **100% Local** — No data leaves your machine. All inference runs on your own hardware via Ollama

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| API Framework | [FastAPI](https://fastapi.tiangolo.com/) (async) |
| HTTP Client | [httpx](https://www.python-httpx.org/) (async) |
| Validation | [Pydantic v2](https://docs.pydantic.dev/) |
| Model Runtime | [Ollama](https://ollama.ai) |
| ASGI Server | [Uvicorn](https://www.uvicorn.org/) |
| Frontend | Vanilla JS + Server-rendered HTML |

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Home page — navigation hub |
| `GET` | `/playground` | Interactive multi-model playground |
| `GET` | `/dashboard` | Benchmark dashboard with charts & history |
| `GET` | `/case-study` | Architecture & project case study |
| `GET` | `/docs` | Swagger interactive API docs |
| `GET` | `/health` | Health check + Ollama connectivity |
| `GET` | `/models` | List available local models |
| `POST` | `/generate` | Generate text from a prompt |
| `POST` | `/generate/structured` | Generate structured JSON output |
| `POST` | `/generate/compare` | Compare responses across multiple models |
| `POST` | `/api/benchmark/run` | Run benchmark suite for a model |
| `POST` | `/api/benchmark/compare` | Benchmark all installed models |
| `GET` | `/api/benchmark` | Get latest benchmark results |
| `GET` | `/api/benchmark/history` | View all past benchmark runs |
| `GET` | `/api/benchmark/status` | Check if a benchmark is currently running |

---

## 📋 Prerequisites

- **Python 3.10+**
- **Ollama** installed and running at `http://localhost:11434`
- At least one model pulled (e.g., `ollama pull qwen2.5-coder:3b`)

---

## ⚡ Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/vamshikittu22/slm.git
cd slm

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Make sure Ollama is running
ollama serve                   # if not already running

# 5. Pull a model (if you haven't already)
ollama pull qwen2.5-coder:3b

# 6. Start the API server
uvicorn main:app --reload --port 8000
```

Open [http://localhost:8000](http://localhost:8000) and you're good to go!

---

## 🏗️ Project Structure

```
slm/
├── main.py                  # FastAPI app — routes, benchmark logic, lifespan
├── models.py                # Pydantic request/response schemas
├── pages.py                 # Server-rendered HTML templates (Home, Playground, Dashboard, Case Study)
├── benchmark.py             # Standalone CLI benchmark script
├── requirements.txt         # Python dependencies
├── benchmark_results.json   # Latest benchmark results (auto-generated)
├── benchmark_history.json   # Full benchmark run history (auto-generated)
└── README.md
```

---

## 🧪 How Benchmarking Works

1. Select a model (or all models) from the **Dashboard**
2. The server fires **10 standardized coding/CS prompts** at the model sequentially
3. For each prompt, it measures:
   - **Latency** (seconds)
   - **Tokens generated**
   - **Tokens per second** (tok/s)
   - **Success/failure status**
4. Results are aggregated into a summary (avg tok/s, avg latency, success rate)
5. Every run is persisted to `benchmark_history.json` with a unique run ID and timestamp
6. The frontend polls `/api/benchmark/status` to show a real-time progress bar

Benchmarks run in the background using `asyncio.create_task()` — the server stays fully responsive while tests execute.

---

## 🎮 Playground

The **Playground** (`/playground`) lets you:

- Select one or more local models
- Type a prompt and choose between **Text** or **JSON** output mode
- Adjust **temperature** and **max tokens**
- Hit **Generate & Compare** to see all model responses side-by-side
- View a comparison summary table with speed metrics and a 🏆 winner badge

---

## 📸 Pages

| Page | URL | Description |
|---|---|---|
| Home | `/` | Feature cards, full API reference table, tech stack |
| Playground | `/playground` | Multi-model prompt comparison UI |
| Dashboard | `/dashboard` | Benchmark runner, KPI cards, prompt-level results, history table |
| Case Study | `/case-study` | Architecture deep-dive explaining tools, models, and workflows |
| API Docs | `/docs` | Auto-generated Swagger/OpenAPI interactive documentation |

---

## 🔧 Configuration

| Variable | Default | Location |
|---|---|---|
| Ollama URL | `http://localhost:11434` | `main.py` → `OLLAMA_BASE_URL` |
| Server Port | `8000` | CLI flag `--port` |
| Benchmark Prompts | 10 coding/CS questions | `main.py` → `PROMPTS` list |
| Max Predict (Benchmark) | 256 tokens | `main.py` → `_run_benchmark_async` |
| HTTP Timeout | 120s (general) / 300s (benchmark) | `main.py` |

---

## 📝 Example API Usage

### Generate Text

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen2.5-coder:3b", "prompt": "Write a Python function to check if a number is prime."}'
```

### Generate Structured JSON

```bash
curl -X POST http://localhost:8000/generate/structured \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen2.5-coder:3b", "prompt": "List 3 programming languages with their use cases."}'
```

### Compare Models

```bash
curl -X POST "http://localhost:8000/generate/compare?prompt=Explain%20recursion&models=qwen2.5-coder:3b,llama3.2&temperature=0.7&max_tokens=512&mode=text"
```

### Run Benchmark

```bash
curl -X POST "http://localhost:8000/api/benchmark/run?model=qwen2.5-coder:3b"
```

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<p align="center">
  Built with ❤️ using <strong>FastAPI</strong> + <strong>Ollama</strong>
</p>
