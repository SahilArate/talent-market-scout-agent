from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.graph import END, START, StateGraph

from scout.graph.routing import route_after_clarity
from scout.graph.state import ScoutState
from scout.nodes.clarify import ask_user, check_clarity


def build_graph():
    """Wire the nodes and edges into a runnable graph."""
    builder = StateGraph(ScoutState)
    builder.add_node("check_clarity", check_clarity)
    builder.add_node("ask_user", ask_user)

    builder.add_edge(START, "check_clarity")
    builder.add_conditional_edges(
        "check_clarity", route_after_clarity, {"ask_user": "ask_user", "done": END}
    )
    builder.add_edge("ask_user", "check_clarity")

    serde = JsonPlusSerializer(
        allowed_msgpack_modules=[("scout.schemas.request", "HiringRequest")]
    )
    return builder.compile(checkpointer=InMemorySaver(serde=serde))