from typing import Literal

from pydantic import BaseModel, Field

CountryCode = Literal[
    "at", "au", "be", "br", "ca", "ch", "de", "es", "fr", "gb",
    "in", "it", "mx", "nl", "nz", "pl", "sg", "us", "za",
]


class HiringRequest(BaseModel):
    """What the user wants to hire for."""

    role: str = Field(min_length=2, description="Job role, e.g. Data Analyst")
    location: str = Field(min_length=2, description="City, state or region")
    country: CountryCode | None = Field(None, description="Country of the location")
    seniority: Literal["junior", "mid", "senior", "lead"] | None = None
    work_mode: Literal["onsite", "hybrid", "remote"] | None = None
    currency: str | None = Field(None, description="ISO code, e.g. INR or USD")


class ClarityCheck(BaseModel):
    """The model's decision on whether to ask the user anything."""

    is_clear: bool
    questions: list[str] = Field(default_factory=list, max_length=3)
    country_code: str | None = Field(
        None,
        description="Two-letter ISO code of the country to search, after applying the user's answers",
    )