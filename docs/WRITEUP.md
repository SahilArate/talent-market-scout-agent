# Talent Market Scout Agent: Write-up

**Live app:** https://talent-market-scout-agent-omega.vercel.app · **Code:** https://github.com/SahilArate/talent-market-scout-agent
**More detail:** [Logic](LOGIC.md) · [Technology](TECHNICAL.md)

## Architecture
One LangGraph `StateGraph` with a typed state:

`check_clarity → (ask_user ↺) → plan_search → fetch_jobs → (broaden_search ↺) → extract_skills × N → analyse_market → write_brief`

- **Why one graph, not many agents:** the task has clear steps and two real decisions. Explicit edges are predictable, testable and easy to explain.
- **State:** `request`, `questions`, `answers`, `plan`, `jobs`, `retry_count`, `skills_by_job`, `analysis`, `notes`, `brief`. `answers`, `notes` and `skills_by_job` have reducers, so updates from several steps or parallel batches accumulate.
- **Model for language, code for numbers:** the model judges clarity, plans, calls the `search_jobs` tool, reads skills and writes text. Python computes demand, pay, skill counts, confidence and outlook. Guardrails in code keep the model's search inside the planned location, country and date range.
- **Scale:** postings are sent to parallel batches of 20 with the `Send` API.

## Human-in-the-loop
`ask_user` calls `interrupt()` with 1 to 3 questions. The checkpointer saves the state under a thread ID, and `Command(resume=answer)` continues from there. The pause has its own node because a resumed node runs again from the start, so no model call is repeated. A clear request never pauses. An unsupported country triggers a question too. After 2 rounds the agent stops asking.

## Failure modes (seen in testing)
- **Skills are under-counted.** Adzuna returns short snippets: SQL appeared in only 15% of 33 Data Analyst ads.
- **Pay is thin.** Only 3 of those 33 ads disclosed a salary, so pay is rated Low.
- **Results vary between runs.** The same request gave 68 postings once and 33 another time, because the model chose title variants that returned nothing.
- **The relevance filter reads titles only**, so it can drop a suitable job with an unusual title.
- **Names are not fully merged:** "Oracle" and "Oracle Corporation" count separately, and generic skills such as "Design" can rank highly.
- **Text is not verified:** numbers inside the model's sentences are not checked against the computed values.
- **Outlook measures demand only**, not how many candidates exist.

## What I would build next
1. A job source with full descriptions.
2. Fixed title variants as a fallback when a search returns nothing.
3. A hand-labelled set of postings to measure skill extraction accuracy.
4. A second pause to approve the search plan, and saved user preferences.
5. Persistent checkpoints and usage limits for the public demo.