from pydantic import BaseModel, Field


class DemandStats(BaseModel):
    total_postings: int
    posted_last_7_days: int
    top_employers: list[tuple[str, int]] = Field(default_factory=list)


class SalaryStats(BaseModel):
    """Yearly pay from employer-disclosed salaries only."""

    currency: str
    disclosed_count: int
    predicted_count: int  # Adzuna estimates, kept out of the figures
    excluded_count: int = 0  # implausible values
    disclosure_share: float  # 0 to 1
    p25: float | None = None
    median: float | None = None
    p75: float | None = None
    job_ids: list[str] = Field(default_factory=list)  # evidence


class SkillStat(BaseModel):
    skill: str
    job_count: int
    share: float  # 0 to 1
    job_ids: list[str]  # evidence behind the number


class MarketAnalysis(BaseModel):
    demand: DemandStats
    salary: SalaryStats
    skills: list[SkillStat] = Field(default_factory=list)
