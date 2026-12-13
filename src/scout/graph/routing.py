from typing import Literal

from scout.graph.state import ScoutState


def route_after_clarity(state: ScoutState) -> Literal["ask_user", "done"]:
    """Pause for the user if there are questions, else continue."""
    return "ask_user" if state.get("questions") else "done"