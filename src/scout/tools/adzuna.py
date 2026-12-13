import time

import httpx
from langchain_core.tools import tool

from scout.config import get_settings
from scout.schemas.job import Job
from scout.schemas.request import CountryCode

BASE_URL = "https://api.adzuna.com/v1/api/jobs"
PAGE_SIZE = 50
MAX_ATTEMPTS = 3


class JobSearchError(Exception):
    """The jobs API could not be reached or rejected the request."""


def _get_page(client: httpx.Client, url: str, params: dict) -> list[dict]:
    """Fetch one page, retrying rate limits, server errors and timeouts."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = client.get(url, params=params)
            if response.status_code == 200:
                return response.json().get("results", [])
            reason = f"HTTP {response.status_code}"
            retryable = response.status_code == 429 or response.status_code >= 500
        except (httpx.TransportError, ValueError) as error:
            reason, retryable = type(error).__name__, True
        if not retryable or attempt == MAX_ATTEMPTS:
            break
        time.sleep(2**attempt)
    # The URL holds our API keys, so it is never put in the message.
    raise JobSearchError(f"Job search failed: {reason}")


@tool(response_format="content_and_artifact")
def search_jobs(
    title: str,
    location: str,
    country: CountryCode,
    max_results: int = 100,
    max_days_old: int = 30,
) -> tuple[str, list[Job]]:
    """Search live job postings.

    Args:
        title: Job title to search for, e.g. "data analyst".
        location: City or region, e.g. "Bangalore".
        country: Two-letter country code, e.g. "in".
        max_results: Maximum number of postings to return (up to 250).
        max_days_old: Only postings newer than this many days.
    """
    settings = get_settings()
    limit = max(1, min(max_results, 250))
    params = {
        "app_id": settings.adzuna_app_id.get_secret_value(),
        "app_key": settings.adzuna_app_key.get_secret_value(),
        "what": title,
        "max_days_old": max_days_old,
        "results_per_page": PAGE_SIZE,
    }
    if location:
        params["where"] = location
    jobs: list[Job] = []
    note = ""
    with httpx.Client(timeout=20) as client:
        for page in range(1, (limit - 1) // PAGE_SIZE + 2):
            try:
                results = _get_page(client, f"{BASE_URL}/{country}/search/{page}", params)
            except JobSearchError as error:
                note = f" {error}"  # keep the pages we already have
                break
            jobs += [Job.from_adzuna(raw) for raw in results]
            if len(results) < PAGE_SIZE:
                break
    jobs = jobs[:limit]
    return f"Found {len(jobs)} postings for '{title}' in {location}.{note}", jobs