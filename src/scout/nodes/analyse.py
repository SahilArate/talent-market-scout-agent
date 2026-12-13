from scout.graph.routing import MIN_POSTINGS
from scout.graph.state import ScoutState
from scout.schemas.analysis import MarketAnalysis
from scout.services.demand import demand_stats
from scout.services.salary import salary_stats
from scout.services.skills import count_skills


def analyse_market(state: ScoutState) -> dict:
    """Merge the batch results and compute the market figures."""
    jobs = state.get("jobs", [])
    skills_by_job = state.get("skills_by_job", {})
    salary = salary_stats(jobs, state["plan"].country)

    notes = [f"Postings analysed: {len(jobs)}; skills read from {len(skills_by_job)}."]
    notes.append("Skills come from short description snippets, so some are missed.")
    if len(jobs) < MIN_POSTINGS:
        notes.append(f"Only {len(jobs)} postings found; treat results as directional.")
    wanted = state["request"].currency
    if wanted and wanted.upper() != salary.currency:
        notes.append(f"Salaries are in {salary.currency}; not converted to {wanted}.")

    analysis = MarketAnalysis(
        demand=demand_stats(jobs), salary=salary, skills=count_skills(skills_by_job)
    )
    return {"analysis": analysis, "notes": notes}