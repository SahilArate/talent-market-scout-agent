import operator
from typing import Annotated, TypedDict

from scout.schemas.request import HiringRequest
from scout.schemas.job import Job
from scout.schemas.plan import SearchPlan
from scout.schemas.analysis import MarketAnalysis
from scout.schemas.brief import MarketBrief


class ScoutState(TypedDict, total=False):
    """Shared state passed between graph nodes."""

    request: HiringRequest  # what the user wants to hire for
    questions: list[str]  # clarifying questions to ask
    answers: Annotated[list[str], operator.add]  # user replies, appended
    retry_count: int  # times the search was broadened (max 2)
    notes: Annotated[list[str], operator.add]  # run notes for the brief
    plan: SearchPlan  # how we will search
    jobs: list[Job]  # unique postings found so far
    skills_by_job: Annotated[dict[str, list[str]], operator.or_]  # merged batches
    analysis: MarketAnalysis  # demand, pay and skills
    brief: MarketBrief  # the final report