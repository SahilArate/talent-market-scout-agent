from scout.graph.routing import route_after_clarity, route_after_fetch
from scout.schemas.job import Job
from scout.services.dedupe import dedupe
from scout.services.salary import salary_stats
from scout.services.skills import count_skills


def job(job_id: str, **fields) -> Job:
    return Job(id=job_id, title=fields.pop("title", "Data Analyst"), **fields)


def test_clarify_or_skip():
    assert route_after_clarity({"questions": ["Which city?"]}) == "ask_user"
    assert route_after_clarity({"questions": []}) == "done"


def test_broadens_at_most_twice():
    assert route_after_fetch({"jobs": [], "retry_count": 1}) == "broaden_search"
    assert route_after_fetch({"jobs": [], "retry_count": 2}) == "analyse_market"


def test_large_result_sets_are_batched():
    sends = route_after_fetch({"jobs": [job(str(i)) for i in range(230)]})
    assert len(sends) == 12
    assert sum(len(s.arg["batch"]) for s in sends) == 230


def test_predicted_and_implausible_salaries_are_excluded():
    jobs = [
        job("1", salary_min=400_000, salary_max=400_000),
        job("2", salary_min=600_000, salary_max=600_000),
        job("3", salary_min=800_000, salary_max=800_000),
        job("4", salary_min=500, salary_max=500),
        job("5", salary_min=900_000, salary_is_predicted=True),
    ]
    stats = salary_stats(jobs, "in")
    assert (stats.median, stats.disclosed_count) == (600_000, 3)
    assert (stats.predicted_count, stats.excluded_count) == (1, 1)


def test_no_salary_at_all():
    assert salary_stats([job("1")], "in").median is None


def test_skill_variants_count_once_per_posting():
    top = count_skills({"1": ["Postgres", "PostgreSQL"], "2": ["postgresql"]})[0]
    assert (top.skill, top.job_count, top.job_ids) == ("PostgreSQL", 2, ["1", "2"])


def test_duplicate_postings_are_removed():
    jobs = [job("1", company="Acme"), job("2", title="data analyst ", company="ACME")]
    assert len(dedupe(jobs)) == 1

def test_no_postings_gives_an_honest_brief_without_the_model():
    from scout.nodes.brief import write_brief
    from scout.schemas.analysis import MarketAnalysis
    from scout.schemas.plan import SearchPlan
    from scout.services.demand import demand_stats

    plan = SearchPlan(role="Falconer", location="Leh", country="in", title_variants=["Falconer"])
    empty = MarketAnalysis(demand=demand_stats([]), salary=salary_stats([], "in"))
    state = {"plan": plan, "analysis": empty, "notes": ["Job search failed: HTTP 500"]}
    brief = write_brief(state)["brief"]
    assert brief.summary.startswith("The jobs search failed.")
    assert brief.insights == []


def test_no_postings_gives_an_honest_brief_without_the_model():
    from scout.nodes.brief import write_brief
    from scout.schemas.analysis import MarketAnalysis
    from scout.schemas.plan import SearchPlan
    from scout.services.demand import demand_stats

    plan = SearchPlan(role="Falconer", location="Leh", country="in", title_variants=["Falconer"])
    empty = MarketAnalysis(demand=demand_stats([]), salary=salary_stats([], "in"))
    state = {"plan": plan, "analysis": empty, "notes": ["Job search failed: HTTP 500"]}
    brief = write_brief(state)["brief"]
    assert brief.summary.startswith("The jobs search failed.")
    assert brief.insights == []


def test_unrelated_titles_are_removed():
    from scout.services.relevance import filter_relevant

    titles = ["Data Analyst - SQL", "Senior Data Analyst", "Data Analytics Lead", "Sales Executive",
              "Data Entry Operator"]
    jobs = [job(str(i), title=title) for i, title in enumerate(titles)]
    kept = [j.title for j in filter_relevant(jobs, ["Data Analyst"])]
    assert kept == titles[:3]
