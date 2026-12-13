from typing import Literal

from pydantic import BaseModel, Field

Topic = Literal["demand", "compensation", "skills"]
Confidence = Literal["High", "Medium", "Low"]
Outlook = Literal["Favourable", "Competitive", "Hard to fill"]


class DraftInsight(BaseModel):
    topic: Topic
    finding: str


class BriefDraft(BaseModel):
    """The parts written by the model."""

    summary: str = Field(description="2-3 sentences on the market")
    insights: list[DraftInsight] = Field(min_length=3, max_length=6)
    suggested_title: str = Field(description="A job title for the ad, e.g. Data Analyst")


class Insight(DraftInsight):
    confidence: Confidence
    posting_count: int


class Recommendations(BaseModel):
    job_title: str
    salary_band: str
    top_skills: list[str]


class MarketBrief(BaseModel):
    """The final report."""

    summary: str
    insights: list[Insight]
    recommendations: Recommendations
    outlook: Outlook
    outlook_reason: str
    run_notes: list[str]
    sources: dict[str, list[str]] = Field(default_factory=dict)
