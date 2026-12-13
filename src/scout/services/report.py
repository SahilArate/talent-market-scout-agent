from scout.schemas.brief import MarketBrief
from scout.schemas.plan import SearchPlan


def brief_title(plan: SearchPlan) -> str:
    """Title from what was actually searched, not what was first typed."""
    return f"Market brief: {plan.role}, {plan.location or plan.country.upper()}"


def to_markdown(brief: MarketBrief, title: str) -> str:
    """Render the brief as a readable report."""
    rec = brief.recommendations
    lines = [f"# {title}", "", "## Summary", brief.summary, "", "## Insights"]
    lines += [
        f"- **{i.topic.title()}** ({i.confidence} confidence, "
        f"{i.posting_count} postings): {i.finding}"
        for i in brief.insights
    ]
    lines += [
        "",
        "## Recommendations",
        f"- **Job title:** {rec.job_title}",
        f"- **Salary band:** {rec.salary_band}",
        f"- **Top skills:** {', '.join(rec.top_skills) or 'Not enough data'}",
        "",
        "## Hiring outlook",
        f"**{brief.outlook}:** {brief.outlook_reason}",
        "",
        "## Run notes",
    ]
    lines += [f"- {note}" for note in brief.run_notes]
    if brief.sources:
        lines += ["", "## Sources"]
        for name, urls in brief.sources.items():
            links = " ".join(f"[{n}]({url})" for n, url in enumerate(urls, 1))
            lines.append(f"- **{name}** ({len(urls)}): {links or 'none'}")
    return "\n".join(lines) + "\n"
