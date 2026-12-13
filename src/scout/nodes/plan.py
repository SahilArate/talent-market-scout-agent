from scout.graph.state import ScoutState
from scout.prompts.plan import PLAN_PROMPT
from scout.schemas.plan import SearchPlan
from scout.services.llm import get_llm


def plan_search(state: ScoutState) -> dict:
    """Turn the request and answers into a concrete search plan."""

    def structured(tier):
        return get_llm(tier).with_structured_output(SearchPlan, method="json_schema")

    chain = PLAN_PROMPT | structured("smart").with_fallbacks([structured("fast")])
    plan = chain.invoke(
        {
            "request": state["request"].model_dump_json(exclude_none=True),
            "answers": "\n".join(state.get("answers", [])) or "none",
        }
    )
    return {"plan": plan, "retry_count": 0, "notes": plan.assumptions}