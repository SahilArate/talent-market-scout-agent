from statistics import median, quantiles

from scout.schemas.analysis import SalaryStats
from scout.schemas.job import Job

CURRENCY = {
    "at": "EUR", "au": "AUD", "be": "EUR", "br": "BRL", "ca": "CAD",
    "ch": "CHF", "de": "EUR", "es": "EUR", "fr": "EUR", "gb": "GBP",
    "in": "INR", "it": "EUR", "mx": "MXN", "nl": "EUR", "nz": "NZD",
    "pl": "PLN", "sg": "SGD", "us": "USD", "za": "ZAR",
}


def _midpoint(job: Job) -> float | None:
    values = [v for v in (job.salary_min, job.salary_max) if v and v > 0]
    return sum(values) / len(values) if values else None


def salary_stats(jobs: list[Job], country: str) -> SalaryStats:
    """Median and middle 50% of employer-disclosed salaries."""
    predicted = sum(1 for j in jobs if j.salary_is_predicted and _midpoint(j))
    values = [v for j in jobs if not j.salary_is_predicted and (v := _midpoint(j))]

    # Far from the median usually means an hourly or monthly figure.
    mid = median(values) if values else 0
    kept = [v for v in values if 0.1 * mid <= v <= 10 * mid]

    stats = SalaryStats(
        currency=CURRENCY[country],
        job_ids=[
            j.id for j in jobs
            if not j.salary_is_predicted and (v := _midpoint(j)) and v in kept
        ],
        disclosed_count=len(kept),
        predicted_count=predicted,
        excluded_count=len(values) - len(kept),
        disclosure_share=round(len(kept) / len(jobs), 2) if jobs else 0,
    )
    if len(kept) >= 2:
        stats.p25, stats.median, stats.p75 = quantiles(kept, n=4, method="inclusive")
    elif kept:
        stats.p25 = stats.median = stats.p75 = kept[0]
    return stats
