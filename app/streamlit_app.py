import uuid
from typing import get_args

import streamlit as st
from langgraph.types import Command

from scout.graph.builder import build_graph
from scout.schemas.request import CountryCode, HiringRequest
from scout.services.report import to_markdown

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


def run(graph_input) -> None:
    """Run the graph until it finishes or pauses, showing each step."""
    try:
        with st.status("Working...", expanded=True) as status:
            for update in st.session_state.graph.stream(
                graph_input, st.session_state.config, stream_mode="updates"
            ):
                for node in update:
                    if node in STEPS:
                        st.write(STEPS[node])
            status.update(label="Done", state="complete")
    except Exception as error:
        st.error(f"The run failed ({type(error).__name__}). Please try again in a minute.")
        st.stop()


def show_report(values: dict) -> None:
    brief, request = values["brief"], values["request"]
    report = to_markdown(brief, f"Market brief: {request.role}, {request.location}")
    st.markdown(report)

    left, right = st.columns(2)
    left.download_button("Download Markdown", report, "brief.md")
    right.download_button("Download JSON", brief.model_dump_json(indent=2), "brief.json")

    st.subheader("Evidence behind the skills")
    jobs = {job.id: job for job in values["jobs"]}
    for skill in values["analysis"].skills:
        with st.expander(f"{skill.skill}: {skill.job_count} postings"):
            for job_id in skill.job_ids:
                job = jobs[job_id]
                st.markdown(f"- [{job.title}]({job.url}) | {job.company or 'Unknown employer'}")
    st.caption("Job data from [Adzuna](https://www.adzuna.com).")


st.set_page_config(page_title="Talent Market Scout", page_icon="🔎")
st.title("Talent Market Scout")

if "graph" not in st.session_state:
    st.session_state.graph = build_graph()

with st.form("request"):
    role = st.text_input("Role", placeholder="Data Analyst")
    location = st.text_input("Location", placeholder="Bangalore")
    country = st.selectbox("Country (optional)", ["", *get_args(CountryCode)])
    currency = st.text_input("Currency (optional)", placeholder="INR")
    started = st.form_submit_button("Create market brief")

if started:
    if len(role.strip()) < 2 or len(location.strip()) < 2:
        st.warning("Please enter a role and a location.")
        st.stop()
    st.session_state.config = {
        "configurable": {"thread_id": str(uuid.uuid4())},
        "max_concurrency": 2,
    }
    request = HiringRequest(
        role=role.strip(),
        location=location.strip(),
        country=country or None,
        currency=currency.strip() or None,
    )
    run({"request": request})

if "config" in st.session_state:
    snapshot = st.session_state.graph.get_state(st.session_state.config)
    if snapshot.interrupts:
        with st.form("clarify", clear_on_submit=True):
            st.info("\n".join(f"- {q}" for q in snapshot.interrupts[0].value["questions"]))
            answer = st.text_input("Your answer")
            if st.form_submit_button("Continue") and answer.strip():
                run(Command(resume=answer.strip()))
                st.rerun()
    elif "brief" in snapshot.values:
        show_report(snapshot.values)