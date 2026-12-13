from langgraph.types import interrupt

from scout.graph.state import ScoutState
from scout.prompts.clarity import CLARITY_PROMPT
from scout.schemas.request import ClarityCheck
from scout.services.llm import get_llm

MAX_ROUNDS = 2


def check_clarity(state: ScoutState) -> dict:
    """Decide whether the request needs clarifying questions."""
    answers = state.get("answers", [])
    if len(answers) >= MAX_ROUNDS:
        return {"questions": [], "notes": ["Still unclear; continued with assumptions."]}

    def structured(tier):
        return get_llm(tier).with_structured_output(ClarityCheck, method="json_schema")

    chain = CLARITY_PROMPT | structured("fast").with_fallbacks([structured("smart")])
    result = chain.invoke(
        {
            "request": state["request"].model_dump_json(exclude_none=True),
            "answers": "\n".join(answers) or "none",
        }
    )
    return {"questions": [] if result.is_clear else result.questions}


def ask_user(state: ScoutState) -> dict:
    """Pause the graph until the user answers."""
    questions = state["questions"]
    reply = interrupt({"questions": questions})
    return {"answers": [f"Asked: {' | '.join(questions)} Answered: {reply}"]}