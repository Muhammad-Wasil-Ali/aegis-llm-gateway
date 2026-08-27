# Aegis — Production-Grade LLM Gateway

A reliability, cost, and traffic-control layer that sits between your application and LLM providers (Groq, OpenRouter) — so a provider outage, a runaway bill, or a traffic spike never becomes _your_ outage.

Built as an OpenAI-compatible drop-in gateway: point your existing OpenAI SDK or LangChain `ChatOpenAI` client at Aegis by changing one `base_url`, and every request now benefits from retries, timeouts, automatic failover, circuit breaking, semantic caching, cost controls, and rate limiting — without changing a single line of your application code.

---

## Why this exists

Every LLM provider goes down. OpenAI, Anthropic, Groq — all of them have had significant outages in 2026 alone. Most AI applications call a provider directly, which means a provider's bad five minutes becomes the application's bad five minutes. Aegis exists to make that not true.

## What it actually does

| Concern                | Feature                                                         | Result                                                               |
| ---------------------- | --------------------------------------------------------------- | -------------------------------------------------------------------- |
| Transient failures     | Retry with exponential backoff (tenacity)                       | Recovers from momentary provider hiccups automatically               |
| Hung requests          | Per-attempt timeouts (`asyncio.wait_for`)                       | No request blocks the gateway indefinitely                           |
| Provider outages       | Automatic fallback chain (Groq → OpenRouter)                    | Caller never sees a provider-specific failure                        |
| Repeated failures      | Redis-backed circuit breaker (closed/open/half-open)            | Stops wasting time on a provider already known to be down            |
| Repeated queries       | Semantic caching (Redis Vector Search, HNSW, cosine similarity) | **~80% latency reduction** on repeated queries (4.12s → 0.81s)       |
| Runaway context/cost   | Token budgeting (tiktoken) + message-count limiting             | Prevents oversized, expensive requests                               |
| Cost per query         | Heuristic-based model routing                                   | Routes simple queries to a smaller/cheaper model, zero added latency |
| Abusive/bursty clients | Per-client rate limiting (Redis, fixed-window)                  | Protects shared resources fairly                                     |
| Traffic spikes         | Concurrency-limited request handling                            | Prevents the gateway from being overwhelmed                          |
| "Is it working?"       | Custom metrics layer (`/metrics`)                               | Live request count, cache hit rate, p50/p95/p99 latency, error count |

---

## Architecture

```mermaid
flowchart TD
    Client([Client App]) -->|POST /chat_route| RL{Rate Limit<br/>Check}
    RL -->|429 if exceeded| Reject1[Reject]
    RL -->|OK| TB{Token Budget<br/>Check}
    TB -->|400 if too large| Reject2[Reject]
    TB -->|OK| Cache{Semantic Cache<br/>Redis Vector Search}
    Cache -->|Hit| Response([Return Cached Response])
    Cache -->|Miss| Router[Heuristic Model Router]
    Router --> Fallback[Fallback Chain]

    subgraph Fallback Chain
        direction TB
        CB1{Circuit Open?<br/>Groq}
        CB1 -->|No| Groq[Call Groq<br/>+ Retry + Timeout]
        CB1 -->|Yes, skip| CB2
        Groq -->|Success| Done1[Return]
        Groq -->|Fail| CB2{Circuit Open?<br/>OpenRouter}
        CB2 -->|No| OR[Call OpenRouter<br/>+ Retry + Timeout]
        OR -->|Success| Done2[Return]
        OR -->|Fail| Fail[All Providers Failed]
    end

    Fallback --> SaveCache[Save to Cache]
    SaveCache --> Response
    Fallback --> Metrics[Record Metrics]
    Cache --> Metrics
```

---

## Tech Stack

- **Framework:** FastAPI (async)
- **LLM Providers:** Groq (primary), OpenRouter (fallback)
- **State/Cache:** Redis Stack (circuit breaker state, semantic cache via RediSearch vector search)
- **Embeddings:** Google Gemini (`gemini-embedding-001`, 768-dim)
- **Resilience:** `tenacity` (retry/backoff), `asyncio.wait_for` (timeouts)
- **Token counting:** `tiktoken`
- **Load testing:** Locust
- **Containerization:** Docker (Redis Stack)

---

## Project Structure

```
aegis-llm-gateway/
├── app/
│   ├── main.py                    # FastAPI entrypoint
│   ├── config.py                  # Settings, env vars
│   ├── routes/
│   │   └── chat_route.py          # Main gateway endpoint + /metrics
│   ├── providers/
│   │   ├── groq_provider.py
│   │   └── openrouter_provider.py
│   ├── core/
│   │   ├── fallback.py            # Provider fallback chain
│   │   ├── circuit_breaker.py     # Redis-backed circuit breaker
│   │   ├── semantic_cache.py      # Redis Vector Search caching
│   │   ├── embeddings.py          # Gemini embeddings
│   │   ├── token_budget.py        # Token counting + message limiting
│   │   ├── model_router.py        # Heuristic complexity-based routing
│   │   ├── rate_limiter.py        # Redis fixed-window rate limiting
│   │   └── request_queue.py       # Concurrency limiting (semaphore)
│   └── metrics/
│       └── metrics.py             # In-memory metrics + percentiles
├── load_tests/
│   └── locustfile.py
├── requirements.txt
├── .env.example
└── README.md
```

---

## Setup

### 1. Clone and install

```bash
git clone https://github.com/<your-username>/aegis-llm-gateway.git
cd aegis-llm-gateway
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start Redis Stack (Docker)

```bash
docker run -d --name gateway-redis -p 6379:6379 -p 8001:8001 redis/redis-stack:latest
```

### 3. Configure environment

Copy `.env.example` to `.env` and fill in your keys:

```
GROQ_API_KEY=your_groq_key
OPENROUTER_API_KEY=your_openrouter_key
GEMINI_API_KEY=your_gemini_key
```

### 4. Run the gateway

```bash
uvicorn app.main:app --reload
```

Visit `http://127.0.0.1:8000/docs` for interactive API docs.

---

## Usage

Aegis exposes an OpenAI-compatible endpoint:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/chat_route \
  -H "Content-Type: application/json" \
  -H "x-api-key: your-client-id" \
  -d '{
    "model": "llama-3.3-70b-versatile",
    "messages": [{"role": "user", "content": "What is the capital of Pakistan?"}]
  }'
```

Check live metrics:

```bash
curl http://127.0.0.1:8000/api/v1/metrics
```

---

## Measured Results

These are real numbers from testing this project, not estimates:

- **Semantic cache hit vs. cold LLM call:** 0.81s vs. 4.12s (**~80% latency reduction**)
- **Load test (Locust, ~20 concurrent users) before fixing a sync-Redis-in-async-route bug:** median 13,000ms, p95 21,000ms
- **After the fix** (moved blocking Redis calls to a thread pool): median **510ms**, p95 6,600ms — a **~96% reduction in median latency** and **~3.5x throughput improvement**

That bug — synchronous Redis client calls silently blocking the FastAPI event loop under concurrent load — was found through load testing, not by inspection. It's a good example of a failure mode that only shows up under real concurrency.

---

## Design Decisions Worth Knowing

- **Retry vs. reject on token overflow:** chose to reject with a clear error (`400`) rather than silently truncating, for transparency to the caller — though a token-based truncation function is also implemented and available as an alternative strategy.
- **Single-turn-only caching:** semantic caching is only applied to the first message in a conversation, to avoid the ambiguity risk of caching context-dependent follow-up questions (e.g., "what about India?").
- **Heuristic model routing over an LLM-based classifier:** an LLM call to judge query complexity would add its own latency, defeating the purpose of routing for speed/cost. Heuristics (keyword + length signals) add effectively zero overhead.
- **Fixed-window rate limiting over sliding-window:** simpler to implement correctly with Redis `INCR`/`EXPIRE`; accepted the known edge-window burst trade-off for this stage of the project, with a true sliding-window (Redis sorted sets) noted as the production upgrade path.
- **Custom lightweight metrics over Prometheus/Grafana:** chosen deliberately for this project's scope — demonstrates the same core concepts (percentile tracking, request counting) without the added infrastructure of a separate metrics stack.

---

## Status

All 12 planned phases are complete: baseline gateway, retry logic, timeouts, fallback chains, circuit breaker, semantic caching, token budgeting, model routing, rate limiting, request queuing, load testing, and observability.

## Author

Muhammad Wasil — [LinkedIn](#) · [GitHub](#)
