from scout.graph.state import ScoutState
from scout.schemas.plan import SearchPlan
from scout.services.dedupe import dedupe
from scout.services.llm import get_llm
from scout.tools.adzuna import search_jobs

PROMPT = (
    "Call search_jobs to collect postings for this plan. Make one call per "
    "title variant and split target_count between the calls.\nPlan: {plan}"
)
MAX_CALLS = 3


def _model_tool_calls(plan: SearchPlan) -> list[dict]:
    """Let the model choose the searches, with a plain fallback if it fails."""
    try:
        llm = get_llm("smart").bind_tools([search_jobs], tool_choice="required")
        calls = llm.invoke(PROMPT.format(plan=plan.model_dump_json())).tool_calls
    except Exception:  # malformed tool call or provider error
        calls = []
    return calls[:MAX_CALLS] or [
        {
            "type": "tool_call",
            "id": f"fallback-{i}",
            "name": "search_jobs",
            "args": {"title": title, "location": plan.location},
        }
        for i, title in enumerate(plan.title_variants)
    ]


def fetch_jobs(state: ScoutState) -> dict:
    """Run the searches, then merge and dedupe the postings."""
    plan = state["plan"]
    jobs = list(state.get("jobs", []))
    notes = []
    for call in _model_tool_calls(plan):
        # Guardrail: country and freshness always follow the plan.
        args = {**call["args"], "country": plan.country, "max_days_old": plan.max_days_old}
        try:
            message = search_jobs.invoke({**call, "args": args})
        except Exception as error:
            notes.append(f"A search was skipped: {type(error).__name__}")
            continue
        jobs += message.artifact
        notes.append(message.content)
    return {"jobs": dedupe(jobs), "notes": notes}