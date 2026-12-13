import operator
from typing import Annotated, TypedDict

from scout.schemas.request import HiringRequest


class ScoutState(TypedDict, total=False):
    """Shared state passed between graph nodes."""

    request: HiringRequest  # what the user wants to hire for
    questions: list[str]  # clarifying questions to ask
    answers: Annotated[list[str], operator.add]  # user replies, appended
    retry_count: int  # times the search was broadened (max 2)
    notes: Annotated[list[str], operator.add]  # run notes for the brief