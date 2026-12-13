from scout.graph.state import ScoutState


def broaden_search(state: ScoutState) -> dict:
    """Loosen one search filter and record what changed."""
    plan = state["plan"]
    attempt = state.get("retry_count", 0) + 1
    if attempt == 1:
        changes = {"max_days_old": 90}
        note = "Too few postings: widened to the last 90 days."
    else:
        changes = {"location": ""}
        note = f"Still too few: widened from {plan.location} to the whole country."
    return {"plan": plan.model_copy(update=changes), "retry_count": attempt, "notes": [note]}