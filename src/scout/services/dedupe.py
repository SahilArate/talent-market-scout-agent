import re

from scout.schemas.job import Job


def _normalise(text: str | None) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def dedupe(jobs: list[Job]) -> list[Job]:
    """Drop repeats: same ID, or same title, company and location."""
    seen: set = set()
    unique: list[Job] = []
    for job in jobs:
        keys = {job.id}
        if job.company:  # without a company, two ads may be different jobs
            keys.add(tuple(map(_normalise, (job.title, job.company, job.location))))
        if not keys & seen:
            unique.append(job)
        seen |= keys
    return unique