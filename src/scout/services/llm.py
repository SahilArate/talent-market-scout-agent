from functools import lru_cache
from typing import Literal

from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_groq import ChatGroq

from scout.config import get_settings


@lru_cache
def get_llm(tier: Literal["fast", "smart"] = "fast") -> ChatGroq:
    """Return a shared, rate-limited Groq chat model."""
    settings = get_settings()
    model = settings.groq_model_fast if tier == "fast" else settings.groq_model_smart
    return ChatGroq(
        model=model,
        api_key=settings.groq_api_key,
        temperature=0,
        reasoning_effort="low",
        timeout=30,
        max_retries=3,
        rate_limiter=InMemoryRateLimiter(requests_per_second=0.4),
    )