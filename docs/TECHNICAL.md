# Technology

What is used, and why.

## Architecture

```mermaid
flowchart LR
    U([User]) --> W["Next.js<br/>Vercel"]
    W -- "HTTPS, NDJSON stream" --> API["FastAPI<br/>Render"]
    CLI[CLI] --> G
    ST[Streamlit] --> G
    API --> G["LangGraph agent"]
    G --> LLM[Groq]
    G --> ADZ[Adzuna API]
    G <--> CP[(In-memory checkpointer)]
```

## Stack

| Technology | Used for | Why |
|---|---|---|
| Python | Agent and API | Best support for LangGraph |
| LangGraph | Flow, state, pause and resume, parallel batches | Explicit graph with `interrupt`, checkpoints and `Send` |
| LangChain | Model, tool and structured output | One standard interface; `@tool` and fallbacks |
| Groq (`gpt-oss-20b`, `gpt-oss-120b`) | Language tasks | Fast, with a free tier; small model reads, large model plans and writes |
| Pydantic | State objects, model output, API input | Bad data fails early |
| Adzuna API | Job postings | Free, official, multi-country; no scraping |
| httpx | Calling Adzuna | Timeouts and clear error types |
| FastAPI, Uvicorn | Backend | Typed, light, easy streaming |
| Next.js, React, TypeScript | Web app | Typed contract with the API; easy Vercel deploy |
| Tailwind CSS | Styling | Small, consistent styling |
| Streamlit | Backup interface | Quick way to test the agent |
| pytest | Tests | Covers routing and calculations without API keys |
| Render, Vercel | Hosting | Free tiers, deploy on push |

## Live progress and the pause

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as FastAPI
    participant G as LangGraph
    B->>A: POST /api/runs
    A->>G: stream(request, thread_id)
    G-->>B: step events
    G-->>B: questions (paused)
    B->>A: POST /api/runs/{id}/answer
    A->>G: Command(resume=answer)
    G-->>B: step events, then result
```

NDJSON over a normal POST was chosen over WebSockets: updates only flow one way, and it is simpler to host.

## Reliability
- Groq: 30 second timeout, 3 retries, a request rate limiter and a fallback between the two models.
- Parallel batches are limited to 2 at a time to respect free-tier limits.
- Failures reach the user as a safe message, with details in the server log.

## Security
- Keys come from environment variables, held as `SecretStr`, and `.env` is not committed.
- API error messages never include the request URL, which holds the Adzuna keys.
- CORS allows only listed sites, and inputs have length limits.
- Tracking parameters are removed from saved job links.
- Not included: login or per-user rate limiting.

## Trade-offs

| Choice | Cost | Next step |
|---|---|---|
| In-memory checkpoints | Paused runs are lost on restart | SQLite or PostgreSQL checkpointer |
| Free hosting | Slow first request | Paid instance |
| Fixed rules for confidence and outlook | Not calibrated | Tune against real hiring data |