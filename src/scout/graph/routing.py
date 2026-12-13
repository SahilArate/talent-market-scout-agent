from typing import Literal

from scout.graph.state import ScoutState


def route_after_clarity(state: ScoutState) -> Literal["ask_user", "done"]:
    """Pause for the user if there are questions, else continue."""
    return "ask_user" if state.get("questions") else "done"


MIN_POSTINGS = 30
MAX_RETRIES = 2


def route_after_fetch(state: ScoutState) -> Literal["broaden", "analyse"]:
    """Broaden at most twice when there are too few postings."""
    too_few = len(state.get("jobs", [])) < MIN_POSTINGS
    if too_few and state.get("retry_count", 0) < MAX_RETRIES:
        return "broaden"
    return "analyse"