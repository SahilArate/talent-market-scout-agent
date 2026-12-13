from pydantic import BaseModel, Field

from scout.schemas.request import CountryCode


class SearchPlan(BaseModel):
    """How we will search, built from the request and the user's answers."""

    role: str = Field(description="Specific job role after clarification")
    location: str = Field(description="City or region to search")
    country: CountryCode
    title_variants: list[str] = Field(
        min_length=1, max_length=3, description="Job titles to search for"
    )
    max_days_old: int = Field(30, ge=1, le=90)
    target_count: int = Field(100, ge=20, le=250)
    assumptions: list[str] = Field(
        default_factory=list, description="Anything assumed or corrected"
    )