# Logic

Every rule the agent follows, and where it lives. **Principle: the model handles language, code handles numbers and decisions that must be repeatable.**

## 1. End-to-end flow

```mermaid
flowchart TD
    A([Request]) --> B{Clear and supported?}
    B -- "no, max 2 rounds" --> C[Pause and ask] --> B
    B -- yes --> D[Plan the search]
    D --> E[Fetch, dedupe, filter]
    E --> F{30 or more postings?}
    F -- "no, retries left" --> G[Broaden] --> E
    F -- "yes, or retries used" --> H["Read skills<br/>parallel batches"]
    H --> I[Compute figures]
    I --> J([Write the brief])
```

## 2. Clarification (`nodes/clarify.py`)
A request is unclear only if the role is too broad, the location is ambiguous, or the country cannot be worked out. Seniority, work mode and currency are optional and never asked about. An unsupported country produces its own question. After 2 rounds the agent stops asking.

## 3. Planning (`nodes/plan.py`)
The model returns a `SearchPlan`: role, location, country, up to 3 title variants, date range, target count and assumptions. The user's answers override the original request.

## 4. Fetching (`nodes/fetch.py`, `tools/adzuna.py`)

```mermaid
flowchart LR
    M[Model picks searches] --> G["Code adds missed titles<br/>and fixes location, country, dates"]
    G --> T[search_jobs tool] --> D[Remove duplicates] --> R[Remove unrelated titles]
```

- **Duplicates:** same ID, or same title, company and location.
- **Relevance:** a job title must contain every key word of one search title. Level words such as "Senior" are ignored.
- **Errors:** rate limits, server errors and timeouts get 3 attempts with backoff. Pages already fetched are kept.

## 5. Broadening (`nodes/broaden.py`)

| Retry | Change |
|---|---|
| 1 | Look back 90 days |
| 2 | Search the whole country |

## 6. Skills (`nodes/extract.py`, `services/skills.py`)

```mermaid
flowchart LR
    J[Postings] --> B1[Batch 1] & B2[Batch 2] & BN[Batch N]
    B1 & B2 & BN --> M[Merge] --> N[Normalise spellings] --> C[Count once per posting]
```

A failed batch is noted and skipped. Variants such as "Postgres" and "PostgreSQL" are merged, and each skill keeps its posting IDs.

## 7. Demand and pay (`services/demand.py`, `services/salary.py`)
- **Demand:** total postings, postings from the last 7 days, top 5 employers.
- **Pay:** only salaries the employer disclosed. Adzuna's predicted values are excluded. Each posting uses the midpoint of its range. Values more than 10 times above or below the median are treated as hourly or monthly figures and dropped. The result is the median and the middle 50%.

## 8. Confidence (`services/confidence.py`)

| Insight | High | Medium | Low |
|---|---|---|---|
| Demand | 50+ postings | 20+ | fewer |
| Pay | 30+ disclosed and 30%+ share | 10+ disclosed | fewer |
| Skills | never (snippets only) | 30+ postings and top skill in 30%+ | otherwise |

## 9. Hiring outlook (`nodes/brief.py`)

```mermaid
flowchart TD
    A{Any postings?} -- no --> H["Hard to fill<br/>cautious default, stated as unmeasured"]
    A -- yes --> B{"100+ and 30%+ new<br/>this week?"}
    B -- yes --> HF[Hard to fill]
    B -- no --> C{30 or more?}
    C -- yes --> CO[Competitive]
    C -- no --> F[Favourable, directional]
```

With no postings the model is not called, so it cannot invent findings. The thresholds are reasoned starting points, not calibrated against hiring results.

## 10. Traceability
The brief's `sources` field lists the job links for all postings, disclosed salaries and the top 5 skills.