import re

from scout.schemas.job import Job

# Words that describe level, not the kind of work.
IGNORED = {"junior", "jr", "mid", "senior", "sr", "lead", "i", "ii", "iii", "and", "of", "the"}


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9+#]+", text.lower())) - IGNORED


def _has(word: str, title_words: set[str]) -> bool:
    """Exact match; long words may differ in their ending (analyst, analytics)."""
    if len(word) < 6:
        return word in title_words
    return any(other.startswith(word[:5]) for other in title_words)


def filter_relevant(jobs: list[Job], titles: list[str]) -> list[Job]:
    """Keep postings whose title contains every key word of one search title."""
    targets = [words for title in titles if (words := _words(title))]
    if not targets:
        return jobs
    return [
        job
        for job in jobs
        if any(all(_has(w, _words(job.title)) for w in target) for target in targets)
    ]