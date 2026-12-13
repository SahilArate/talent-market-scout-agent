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
    "Outlook: 'Hard to fill' for high demand with scarce skills or premium pay, "
    "'Competitive' for many employers hiring the same profile, "
    "'Favourable' otherwise.\n\n"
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


def write_brief(state: ScoutState) -> dict:
    """Model writes the wording; code adds numbers, confidence and notes."""
    plan, analysis = state["plan"], state["analysis"]

    def structured(tier):
        return get_llm(tier).with_structured_output(BriefDraft, method="json_schema")

    chain = structured("smart").with_fallbacks([structured("fast")])
    draft = chain.invoke(
        PROMPT.format(
            role=plan.role,
            location=plan.location or plan.country,
            figures=analysis.model_dump_json(exclude={"skills": {"__all__": {"job_ids"}}}),
        )
    )

    insights = []
    for item in draft.insights:
        confidence, count = rate(item.topic, analysis)
        insights.append(Insight(**item.model_dump(), confidence=confidence, posting_count=count))

    brief = MarketBrief(
        summary=draft.summary,
        insights=insights,
        recommendations=Recommendations(
            job_title=draft.suggested_title,
            salary_band=_salary_band(analysis),
            top_skills=[s.skill for s in analysis.skills[:5]],
        ),
        outlook=draft.outlook,
        outlook_reason=draft.outlook_reason,
        run_notes=state.get("answers", []) + state.get("notes", []),
    )
    return {"brief": brief}