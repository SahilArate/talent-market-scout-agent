from typing import Literal

from scout.graph.state import ScoutState

from langgraph.types import Send

from scout.nodes.extract import fan_out

def route_after_clarity(state: ScoutState) -> Literal["ask_user", "done"]:
    """Pause for the user if there are questions, else continue."""
    return "ask_user" if state.get("questions") else "done"


MIN_POSTINGS = 30
MAX_RETRIES = 2


def route_after_fetch(state: ScoutState) -> str | list[Send]:
    """Broaden at most twice, else analyse the postings in parallel batches."""
    too_few = len(state.get("jobs", [])) < MIN_POSTINGS
    if too_few and state.get("retry_count", 0) < MAX_RETRIES:
        return "broaden_search"
    return fan_out(state) or "analyse_market"