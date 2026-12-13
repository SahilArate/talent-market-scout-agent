from collections import Counter
from datetime import datetime, timedelta, timezone

from scout.schemas.analysis import DemandStats
from scout.schemas.job import Job


def demand_stats(jobs: list[Job], now: datetime | None = None) -> DemandStats:
    """Posting volume, recency and the employers hiring most."""
    week_ago = (now or datetime.now(timezone.utc)) - timedelta(days=7)
    employers = Counter(job.company.strip() for job in jobs if job.company)
    return DemandStats(
        total_postings=len(jobs),
        posted_last_7_days=sum(1 for j in jobs if j.created and j.created >= week_ago),
        top_employers=employers.most_common(5),
    )