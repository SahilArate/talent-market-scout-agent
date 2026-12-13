import re
from datetime import datetime

from pydantic import BaseModel


class Job(BaseModel):
    """One job posting, normalised from the jobs API."""

    id: str
    title: str
    description: str = ""
    company: str | None = None
    location: str | None = None
    created: datetime | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    salary_is_predicted: bool = False  # estimated by Adzuna, not by the employer
    url: str | None = None

    @classmethod
    def from_adzuna(cls, raw: dict) -> "Job":
        company = raw.get("company") or {}
        location = raw.get("location") or {}
        return cls(
            id=str(raw["id"]),
            title=raw.get("title", ""),
            description=raw.get("description", ""),
            company=company.get("display_name"),
            location=location.get("display_name"),
            created=raw.get("created"),
            salary_min=raw.get("salary_min"),
            salary_max=raw.get("salary_max"),
            salary_is_predicted=raw.get("salary_is_predicted") or False,
            url=re.sub(r"(?<=[?&])utm_[a-z]+=[^&]*&?", "", raw.get("redirect_url") or "").rstrip("?&") or None,
        )
