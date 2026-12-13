"""Runs the agent graph and turns its progress into API events."""

import logging
from collections.abc import Iterator
from functools import lru_cache

from scout.api.schemas import JobLink, RunEvent, SkillEvidence
from scout.graph.builder import build_graph
from scout.services.report import brief_title, to_markdown

logger = logging.getLogger(__name__)

STEPS = {
    "check_clarity": "Checked the request",
    "ask_user": "Received your answers",
    "plan_search": "Planned the search",
    "fetch_jobs": "Fetched job postings",
    "broaden_search": "Broadened the search",
    "extract_skills": "Read skills from a batch",
    "analyse_market": "Analysed the market",
    "write_brief": "Wrote the brief",
}


@lru_cache
def get_graph():
    """One graph per server, so paused runs can be resumed."""
    return build_graph()


def _config(run_id: str) -> dict:
    return {"configurable": {"thread_id": run_id}, "max_concurrency": 2}


def is_waiting(run_id: str) -> bool:
    """True if this run is paused for the user's answer."""
    return bool(get_graph().get_state(_config(run_id)).interrupts)


def _evidence(values: dict) -> list[SkillEvidence]:
    jobs = {job.id: job for job in values.get("jobs", [])}
    pay_ids = values["analysis"].salary.job_ids
    pay = SkillEvidence(
        skill="Disclosed salaries",
        job_count=len(pay_ids),
        jobs=[
            JobLink(title=jobs[i].title, company=jobs[i].company, url=jobs[i].url)
            for i in pay_ids
        ],
    )
    return [pay] + [
        SkillEvidence(
            skill=skill.skill,
            job_count=skill.job_count,
            jobs=[
                JobLink(title=jobs[i].title, company=jobs[i].company, url=jobs[i].url)
                for i in skill.job_ids
            ],
        )
        for skill in values["analysis"].skills
    ]


def stream_run(run_id: str, graph_input) -> Iterator[RunEvent]:
    """Yield a step event per node, then questions, a result or an error."""
    graph, config = get_graph(), _config(run_id)
    try:
        for update in graph.stream(graph_input, config, stream_mode="updates"):
            for node in update:
                if node in STEPS:
                    yield RunEvent(type="step", run_id=run_id, message=STEPS[node])

        snapshot = graph.get_state(config)
        if snapshot.interrupts:
            questions = snapshot.interrupts[0].value["questions"]
            yield RunEvent(type="questions", run_id=run_id, questions=questions)
            return

        values = snapshot.values
        brief = values["brief"]
        yield RunEvent(
            type="result",
            run_id=run_id,
            brief=brief,
            markdown=to_markdown(brief, brief_title(values["plan"])),
            evidence=_evidence(values),
        )
    except Exception:
        # Details go to the server log; the user gets a safe message.
        logger.exception("Run %s failed", run_id)
        yield RunEvent(
            type="error",
            run_id=run_id,
            message="The run failed. Please try again in a minute.",
        )
