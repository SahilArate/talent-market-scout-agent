# Talent Market Scout Agent

**Turning a one-line hiring request into an evidence-backed talent market brief.**

A human-in-the-loop agent built with LangGraph and LangChain. You give it a role and a location; it asks for anything it is missing, gathers real job postings, and reports demand, pay, skills and hiring outlook, with a confidence tag on every insight.

**Live demo:** https://talent-market-scout-agent-omega.vercel.app
**API:** https://talent-market-scout-agent-o5he.onrender.com/health

> The free backend sleeps when idle, so the first request can be slow. A full run takes about a minute or more because of free LLM rate limits.

**Documentation:** [Write-up](docs/WRITEUP.md) · [Logic](docs/LOGIC.md) · [Technology](docs/TECHNICAL.md)

---

## Contents

1. [The problem](#1-the-problem)
2. [The approach](#2-the-approach)
3. [Why this design](#3-why-this-design)
4. [Architecture](#4-architecture)
5. [The agent graph](#5-the-agent-graph)
6. [Human-in-the-loop](#6-human-in-the-loop)
7. [How the numbers are made](#7-how-the-numbers-are-made)
8. [Handling failures and edge cases](#8-handling-failures-and-edge-cases)
9. [Results from real runs](#9-results-from-real-runs)
10. [Quick start](#10-quick-start)
11. [API](#11-api)
12. [Deployment](#12-deployment)
13. [Repository layout](#13-repository-layout)
14. [Known limitations](#14-known-limitations)
15. [What next](#15-what-next)

---

## 1. The problem

A recruiting client asks: *how competitive is this role here, what should we pay, and which skills should the job description lead with?* Answering by hand takes hours per role and is rarely backed by traceable evidence.

Automating it is harder than calling an LLM:

- **Requests are vague.** "Engineer in Texas" names neither a discipline nor a city.
- **Data is messy.** Duplicates, missing salaries, estimated salaries and short descriptions.
- **LLMs can invent numbers.** A confident but wrong salary is worse than none.
- **Things fail.** Rate limits, timeouts and malformed model output.

## 2. The approach

**The model handles language. Python handles numbers.**

| Done by the model | Done by code |
|---|---|
| Decides whether to ask questions | Deduplication |
| Plans the search and calls the job tool | Salary median and middle 50% |
| Reads skills from postings | Demand and skill counts |
| Writes the summary and findings | Confidence tags and hiring outlook |

Every model reply that drives the program is validated with a **Pydantic** schema, and every skill keeps the IDs of the postings behind it.

## 3. Why this design

| Decision | Why | Trade-off |
|---|---|---|
| Explicit `StateGraph`, not a free-running agent | Predictable, testable, easy to explain | Less flexible |
| One workflow, not many agents | The task has clear steps; more agents add cost and failure points | No agent-to-agent reasoning |
| `interrupt()` in its own node | A resumed node restarts, so no LLM call is repeated | One extra node |
| Numbers computed in code | Repeatable and checkable | Fixed rules instead of model judgement |
| Small model for extraction, larger for planning and writing | Saves free-tier tokens | Two models to manage |
| Parallel batches with the `Send` API | Fits the context window and scales past 200 postings | Needs rate limiting |

## 4. Architecture

```mermaid
flowchart LR
    U[User] --> F["Next.js + TypeScript<br/>Vercel"]
    F -- "HTTP + NDJSON stream" --> A["FastAPI<br/>Render"]
    A --> G["LangGraph agent"]
    G --> L["Groq LLMs"]
    G --> J["Adzuna jobs API"]
    G <--> C[("Checkpointer<br/>in memory")]
```

The same agent also runs from the command line and a Streamlit page, because the logic lives in `src/scout` and every interface is a thin layer over it.

## 5. The agent graph

```mermaid
flowchart TD
    S([Request]) --> CC[check_clarity]
    CC -- unclear --> AU["ask_user<br/>interrupt()"]
    AU --> CC
    CC -- clear --> P[plan_search]
    P --> F[fetch_jobs]
    F -- "under 30, retries left" --> B[broaden_search]
    B --> F
    F -- "one Send per 20 postings" --> E["extract_skills<br/>parallel"]
    E --> AM[analyse_market]
    F -- "no postings" --> AM
    AM --> W[write_brief]
    W --> Z([Market brief])
```

| Node | What it does |
|---|---|
| `check_clarity` | Asks for up to 3 questions if the role or location is ambiguous |
| `ask_user` | Pauses the graph and records the answer |
| `plan_search` | Produces role, location, country, title variants and assumptions |
| `fetch_jobs` | The model calls the `search_jobs` tool; code adds any missed title, then dedupes and removes unrelated titles |
| `broaden_search` | First retry looks back 90 days; second searches the whole country |
| `extract_skills` | Reads skills from one batch |
| `analyse_market` | Computes demand, pay and skills |
| `write_brief` | Model writes; code adds numbers, confidence, outlook and notes |

### State

| Field | Meaning |
|---|---|
| `request` | The hiring request |
| `questions`, `answers` | Clarification round (answers accumulate) |
| `plan` | The search plan |
| `jobs` | Unique postings |
| `retry_count` | Times the search was broadened |
| `skills_by_job` | Merged results of the parallel batches |
| `analysis` | Computed demand, pay and skills |
| `notes` | Run notes (accumulate) |
| `brief` | The final report |

## 6. Human-in-the-loop

```mermaid
sequenceDiagram
    participant U as User
    participant API
    participant G as Graph
    U->>API: POST /api/runs
    API->>G: stream(request, thread_id)
    G-->>API: interrupt(questions)
    API-->>U: questions + run_id
    Note over G: state saved by the checkpointer
    U->>API: POST /api/runs/{run_id}/answer
    API->>G: Command(resume=answer)
    G-->>U: progress, then the brief
```

A clear request skips the pause. If it is still unclear after 2 rounds, the agent continues and says so in the run notes.

## 7. How the numbers are made

**Demand:** postings analysed, how many are from the last 7 days, and the top 5 employers.

**Pay:** employer-disclosed salaries only. Adzuna's predicted salaries are counted separately and excluded. Values more than 10 times above or below the median are dropped. The report shows the median, the middle 50% and the share of postings that disclose pay.

**Skills:** counted once per posting, with variants merged ("Postgres" and "PostgreSQL").

**Confidence**

| Insight | High | Medium | Low |
|---|---|---|---|
| Demand | 50+ postings | 20+ | fewer |
| Pay | 30+ disclosed and 30%+ share | 10+ disclosed | fewer |
| Skills | never, as descriptions are snippets | 30+ postings and top skill in 30%+ | otherwise |

**Hiring outlook**

| Outlook | Rule |
|---|---|
| Hard to fill | 100+ postings and 30%+ posted in the last 7 days |
| Competitive | 30+ postings |
| Favourable | fewer than 30 (directional only) |

These thresholds are reasoned starting points, not calibrated against hiring outcomes.

## 8. Handling failures and edge cases

| Case | What happens |
|---|---|
| Vague request or vague answer | Asks again, at most 2 rounds |
| Too few postings | Broadens twice, then continues and notes it |
| More than 200 postings | Batches of 20, two at a time |
| No salary data | Says there is not enough pay data |
| Adzuna rate limit or timeout | 3 attempts with backoff; keeps pages already fetched |
| Bad tool call from the model | Falls back to the planned searches |
| Bad structured output | Falls back to the other model |
| A skill batch fails | Skipped and noted; the run continues |
| Unsupported country | Pauses and asks for another location |
| No postings at all | A fixed honest brief; the model is not called |
| API keys | Read from environment variables, never written to error messages |

## 9. Results from real runs

| Request | Postings | Disclosed pay | Median | Saved in |
|---|---|---|---|---|
| Data Analyst, Bangalore | 33 | 3 | INR 1,450,000 | `samples/clear-request` |
| Engineer, Texas (clarified to Software Engineer, Austin) | 70 | 8 | USD 178,525 | `samples/ambiguous-request` |

Every brief includes a `sources` list of job links behind its figures. Figures are a snapshot from 13 December 2026.

## 10. Quick start

Needs Python 3.11+, Node.js 20.9+, a [Groq](https://console.groq.com) key and an [Adzuna](https://developer.adzuna.com) key.

```bash
pip install -e .
cp .env.example .env        # add your keys
```

```bash
# terminal 1: API
uvicorn scout.api.main:app --port 8000

# terminal 2: web app on http://localhost:3000
cd frontend && npm install && npm run build && npm start
```

Other ways to run it:

```bash
python -m scout.cli "Data Analyst" "Bangalore" --country in --save my-run
streamlit run app/streamlit_app.py
python -m pytest
```

## 11. API

| Method | Path | Body |
|---|---|---|
| GET | `/health` | none |
| POST | `/api/runs` | `role`, `location`, optional `country`, `currency` |
| POST | `/api/runs/{run_id}/answer` | `answer` |

Both POST routes stream one JSON event per line: `step`, `questions`, `result` or `error`.

## 12. Deployment

| Part | Host | Settings |
|---|---|---|
| Backend | Render | Build `pip install -e .`; start `uvicorn scout.api.main:app --host 0.0.0.0 --port $PORT`; set `GROQ_API_KEY`, `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `FRONTEND_ORIGINS` |
| Frontend | Vercel | Root directory `frontend`; set `NEXT_PUBLIC_API_URL` |

## 13. Repository layout

```text
src/scout/
  graph/      state, routing, graph wiring
  nodes/      one file per step
  tools/      Adzuna LangChain tool
  schemas/    Pydantic models
  services/   salary, demand, skills, confidence, dedupe, report, LLM setup
  prompts/    prompts
  api/        FastAPI app
frontend/     Next.js app
app/          Streamlit page
tests/        unit tests
samples/      two sample runs
docs/         write-up
```

## 14. Known limitations

- Adzuna returns short description snippets, so skills are under-counted.
- Job ads measure demand, not candidate supply.
- The relevance filter checks job titles only.
- Results can vary between runs, as the model chooses the title variants.
- The final retry searches the whole country and mixes in other locations.
- No currency conversion.
- Numbers inside the model's wording are not automatically verified.
- Paused runs live in memory and are lost when the server restarts or sleeps.
- The public demo has no login or per-user limit.

## 15. What next

A richer job source, a relevance filter, a hand-labelled set to measure skill extraction accuracy, search plan approval, saved preferences and persistent checkpoints.

---

Job data from [Adzuna](https://www.adzuna.com). This is an assessment project; commercial use needs an agreement with Adzuna.