# Talent Market Scout Agent

A human-in-the-loop agent (LangGraph + LangChain + Groq) that turns a hiring request into an evidence-backed market brief using real Adzuna job postings.

## Flow

```mermaid
flowchart TD
    A[Request] --> B{Clear?}
    B -- no --> C[Ask user: interrupt] --> B
    B -- yes --> D[Plan search]
    D --> E[Fetch and dedupe]
    E --> F{30+ postings?}
    F -- "no, max 2 times" --> G[Broaden] --> E
    F -- "yes or retries used" --> H[Extract skills in parallel batches]
    H --> I[Compute demand, pay, skills]
    I --> J[Write brief]
```

**Design rule:** the model reads and writes text; Python computes numbers, confidence and outlook.

## Setup

Needs Python 3.11+, a [Groq](https://console.groq.com) key and an [Adzuna](https://developer.adzuna.com) key.

```bash
pip install -e .
cp .env.example .env   # add your keys
```

## Run

```bash
streamlit run app/streamlit_app.py
python -m scout.cli "Data Analyst" "Bangalore" --country in --save my-run
python -m pytest
```

Sample runs are in [`samples/`](samples/).

## Confidence rules

| Insight | High | Medium | Low |
|---|---|---|---|
| Demand | 50+ postings | 20+ | fewer |
| Pay | 30+ disclosed and 30%+ share | 10+ disclosed | fewer |
| Skills | never (snippets only) | 30+ postings and top skill in 30%+ | otherwise |

## Hiring outlook rules

- **Hard to fill:** 100+ postings and 30%+ posted in the last 7 days
- **Competitive:** 30+ postings
- **Favourable:** fewer than 30 (directional only)

## Known limitations

- Adzuna returns short description snippets, so skills are under-counted.
- Job ads measure demand, not candidate supply.
- No relevance filter: broad title variants can add off-target postings.
- The final retry searches the whole country, mixing in other locations.
- No currency conversion; implausible salaries are dropped by a simple rule.
- Numbers inside the model's wording are not automatically verified.
- Paused runs are kept in memory and lost on restart.
- Groq's free limits make large searches slow.

## Data and terms

Job data from [Adzuna](https://www.adzuna.com). This is an assessment project; commercial use needs an agreement with Adzuna.