# Talent Market Scout Agent: Write-up

## Architecture
A LangGraph `StateGraph`: check clarity → plan → fetch → (broaden) → extract skills → analyse → write brief.
- **State** holds the request, questions, answers, plan, jobs, retry count, skills per job, analysis, brief and run notes. Answers, notes and batch results use reducers so they accumulate.
- **Routing is in the graph:** clarify or skip, and fetch again or analyse.
- **Model vs code:** the model asks questions, plans, calls the search tool, reads skills and writes text. Code computes salary, demand, skill counts, confidence and outlook, so results are repeatable.
- **Parallelism:** postings are split into batches of 20 with the Send API.

## Human-in-the-loop
`ask_user` calls `interrupt()` with up to 3 questions. A checkpointer saves the state, and `Command(resume=answer)` continues on the same thread. The pause is in its own node because a resumed node runs again from the start, so no LLM call is repeated. After 2 rounds the agent continues and notes the assumption.

## Failure modes seen in testing
- **Skills are under-counted:** Adzuna gives short snippets, so SQL appeared in only 9% of Data Analyst ads.
- **Pay is thin:** only 10% of Bangalore ads disclosed salary, so it is rated Low.
- **Employer names split:** "Oracle" and "Oracle Corporation" count separately.
- **Generic skills** such as "Designing Software Applications" can rank highly.
- **Conflicting locations:** "Texas" with the answer "Belgaum" passed the clarity check; the planner corrected the country and recorded it.
- **One tool call at a time:** the model skipped a title variant, so code now adds any missing search.

## What I would build next
1. A richer job source with full descriptions.
2. A relevance filter and employer-name merging.
3. A hand-labelled set of postings to measure skill extraction accuracy.
4. Search plan approval (a second pause) and saved user preferences.
5. Persistent checkpoints and usage limits for the public demo.