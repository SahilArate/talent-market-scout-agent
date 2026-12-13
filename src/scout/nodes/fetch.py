from scout.graph.state import ScoutState
from scout.schemas.plan import SearchPlan
from scout.services.dedupe import dedupe
from scout.services.llm import get_llm
from scout.tools.adzuna import search_jobs
from scout.services.relevance import filter_relevant

PROMPT = (
    "Call search_jobs to collect postings for this plan. Make one call per "
    "title variant and split target_count between the calls.\nPlan: {plan}"
)
MAX_CALLS = 3


def _model_tool_calls(plan: SearchPlan) -> list[dict]:
    """Model-chosen searches, plus any planned title it left out."""
    try:
        llm = get_llm("smart").bind_tools([search_jobs], tool_choice="required")
        calls = llm.invoke(PROMPT.format(plan=plan.model_dump_json())).tool_calls
    except Exception:  # malformed tool call or provider error
        calls = []
    searched = {str(c["args"].get("title", "")).lower() for c in calls}
    share = plan.target_count // len(plan.title_variants)
    calls += [
        {
            "type": "tool_call",
            "id": f"planned-{i}",
            "name": "search_jobs",
            "args": {"title": title, "location": plan.location, "max_results": share},
        }
        for i, title in enumerate(plan.title_variants)
        if title.lower() not in searched
    ]
    return calls[:MAX_CALLS]


def fetch_jobs(state: ScoutState) -> dict:
    """Run the searches, then merge and dedupe the postings."""
    plan = state["plan"]
    jobs = list(state.get("jobs", []))
    notes = []
    for call in _model_tool_calls(plan):
        # Guardrail: country and freshness always follow the plan.
        args = {**call["args"], "location": plan.location, "country": plan.country, "max_days_old": plan.max_days_old}
        try:
            message = search_jobs.invoke({**call, "args": args})
        except Exception as error:
            notes.append(f"A search was skipped: {type(error).__name__}")
            continue
        jobs += message.artifact
        notes.append(message.content)
    unique = dedupe(jobs)
    relevant = filter_relevant(unique, [plan.role, *plan.title_variants])
    if removed := len(unique) - len(relevant):
        notes.append(f"Removed {removed} postings with unrelated job titles.")
    return {"jobs": relevant, "notes": notes}