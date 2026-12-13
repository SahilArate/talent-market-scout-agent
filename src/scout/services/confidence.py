from scout.schemas.analysis import MarketAnalysis
from scout.schemas.brief import Confidence, Topic


def rate(topic: Topic, analysis: MarketAnalysis) -> tuple[Confidence, int]:
    """Return the confidence tag and the number of postings behind it."""
    total = analysis.demand.total_postings

    if topic == "demand":
        level = "High" if total >= 50 else "Medium" if total >= 20 else "Low"
        return level, total

    if topic == "compensation":
        count = analysis.salary.disclosed_count
        if count >= 30 and analysis.salary.disclosure_share >= 0.3:
            return "High", count
        return ("Medium" if count >= 10 else "Low"), count

    # Skills come from short snippets, so they are never rated High.
    top = analysis.skills[0] if analysis.skills else None
    if top and total >= 30 and top.share >= 0.3:
        return "Medium", top.job_count
    return "Low", top.job_count if top else 0