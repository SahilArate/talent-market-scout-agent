from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.graph import END, START, StateGraph

from scout.graph.routing import route_after_clarity, route_after_fetch
from scout.graph.state import ScoutState
from scout.nodes.broaden import broaden_search
from scout.nodes.clarify import ask_user, check_clarity
from scout.nodes.fetch import fetch_jobs
from scout.nodes.plan import plan_search

# Our own types that the checkpointer is allowed to restore.
STATE_TYPES = [
    ("scout.schemas.request", "HiringRequest"),
    ("scout.schemas.plan", "SearchPlan"),
    ("scout.schemas.job", "Job"),
]


def build_graph():
    """Wire the nodes and edges into a runnable graph."""
    builder = StateGraph(ScoutState)
    builder.add_node("check_clarity", check_clarity)
    builder.add_node("ask_user", ask_user)
    builder.add_node("plan_search", plan_search)
    builder.add_node("fetch_jobs", fetch_jobs)
    builder.add_node("broaden_search", broaden_search)

    builder.add_edge(START, "check_clarity")
    builder.add_conditional_edges(
        "check_clarity",
        route_after_clarity,
        {"ask_user": "ask_user", "done": "plan_search"},
    )
    builder.add_edge("ask_user", "check_clarity")
    builder.add_edge("plan_search", "fetch_jobs")
    builder.add_conditional_edges(
        "fetch_jobs",
        route_after_fetch,
        {"broaden": "broaden_search", "analyse": END},  # analysis comes next
    )
    builder.add_edge("broaden_search", "fetch_jobs")

    serde = JsonPlusSerializer(allowed_msgpack_modules=STATE_TYPES)
    return builder.compile(checkpointer=InMemorySaver(serde=serde))