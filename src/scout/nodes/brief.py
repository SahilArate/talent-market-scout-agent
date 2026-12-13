from scout.graph.state import ScoutState
from scout.schemas.analysis import MarketAnalysis
from scout.schemas.brief import BriefDraft, Insight, MarketBrief, Recommendations
from scout.services.confidence import rate
from scout.services.llm import get_llm

PROMPT = (
    "Write a market brief for a recruiter's client.\n"
    "Use only the figures below. Never invent or recalculate a number.\n"
    "Cover demand, compensation and skills. If pay data is thin, say so.\n"
    "Job ads show demand, not how many candidates exist.\n"
    "Never claim a trend or growth: the data is a single snapshot.\n\n"
    "Role: {role}\nLocation: {location}\nFigures: {figures}"
)


def _salary_band(analysis: MarketAnalysis) -> str:
    pay = analysis.salary
    if pay.median is None:
        return "Not enough disclosed salaries to suggest a band."
    return (
        f"{pay.currency} {pay.p25:,.0f} to {pay.p75:,.0f} per year "
        f"(median {pay.median:,.0f}, from {pay.disclosed_count} postings)"
    )


def _outlook(analysis: MarketAnalysis) -> tuple[str, str]:
    """Rule-based outlook from demand. It does not measure candidate supply."""
    total, recent = analysis.demand.total_postings, analysis.demand.posted_last_7_days
    facts = f"{total} relevant ads, {recent} posted in the last 7 days."
    if total >= 100 and recent / total >= 0.3:
        return "Hard to fill", f"Very high hiring demand: {facts}"
    if total >= 30:
        return "Competitive", f"Many employers are hiring: {facts}"
    return "Favourable", f"Limited competing demand, directional only: {facts}"


def _empty_brief(state: ScoutState) -> MarketBrief:
    """With no postings there is nothing to summarise, so the model is not called."""
    notes = state.get("notes", [])
    failed = any("failed" in note or "skipped" in note for note in notes)
    cause = "The jobs search failed." if failed else "No matching job ads were found."
    return MarketBrief(
        summary=f"{cause} No market conclusions can be drawn from this run.",
        insights=[],
        recommendations=Recommendations(
            job_title=state["plan"].role,
            salary_band="No salary data.",
            top_skills=[],
        ),
        outlook="Hard to fill",
        outlook_reason=f"{cause} This is a cautious default, not a measurement.",
        run_notes=state.get("answers", []) + notes,
    )


def _sources(state: ScoutState) -> dict[str, list[str]]:
    """Posting links behind each figure, so every number can be checked."""
    analysis = state["analysis"]
    urls = {job.id: job.url for job in state.get("jobs", []) if job.url}
    groups = {"All postings analysed": list(urls)}
    groups["Disclosed salaries"] = analysis.salary.job_ids
    groups |= {f"Skill: {s.skill}": s.job_ids for s in analysis.skills[:5]}
    return {name: [urls[i] for i in ids if i in urls] for name, ids in groups.items()}


def write_brief(state: ScoutState) -> dict:
    """Model writes the wording; code adds numbers, confidence and outlook."""
    plan, analysis = state["plan"], state["analysis"]
    if analysis.demand.total_postings == 0:
        return {"brief": _empty_brief(state)}

    def structured(tier):
        return get_llm(tier).with_structured_output(BriefDraft, method="json_schema")

    chain = structured("smart").with_fallbacks([structured("fast")])
    draft = chain.invoke(
        PROMPT.format(
            role=plan.role,
            location=plan.location or plan.country,
            figures=analysis.model_dump_json(exclude={"salary": {"job_ids"}, "skills": {"__all__": {"job_ids"}}}),
        )
    )

    insights = []
    for item in draft.insights:
        confidence, count = rate(item.topic, analysis)
        insights.append(Insight(**item.model_dump(), confidence=confidence, posting_count=count))

    outlook, reason = _outlook(analysis)
    brief = MarketBrief(
        summary=draft.summary,
        insights=insights,
        recommendations=Recommendations(
            job_title=draft.suggested_title,
            salary_band=_salary_band(analysis),
            top_skills=[s.skill for s in analysis.skills[:5]],
        ),
        outlook=outlook,
        outlook_reason=reason,
        run_notes=state.get("answers", []) + state.get("notes", []),
        sources=_sources(state),
    )
    return {"brief": brief}
