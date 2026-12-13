from typing import Literal

from pydantic import BaseModel, Field

from scout.schemas.brief import MarketBrief


class AnswerRequest(BaseModel):
    answer: str = Field(min_length=1, max_length=500)


class JobLink(BaseModel):
    title: str
    company: str | None = None
    url: str | None = None


class SkillEvidence(BaseModel):
    skill: str
    job_count: int
    jobs: list[JobLink]


class RunEvent(BaseModel):
    """One line of the progress stream sent to the frontend."""

    type: Literal["step", "questions", "result", "error"]
    run_id: str
    message: str | None = None
    questions: list[str] | None = None
    brief: MarketBrief | None = None
    markdown: str | None = None
    evidence: list[SkillEvidence] | None = None