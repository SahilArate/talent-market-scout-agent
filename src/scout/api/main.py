"""FastAPI entry point: start a run, answer its questions, stream progress."""

import uuid
from collections.abc import Iterator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langgraph.types import Command
from pydantic import Field

from scout.api.schemas import AnswerRequest
from scout.api.service import is_waiting, stream_run
from scout.config import get_settings
from scout.schemas.request import HiringRequest


class StartRequest(HiringRequest):
    """Public input, with size limits."""

    role: str = Field(min_length=2, max_length=80)
    location: str = Field(min_length=2, max_length=80)
    currency: str | None = Field(None, min_length=3, max_length=3)


app = FastAPI(title="Talent Market Scout API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in get_settings().frontend_origins.split(",")],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


def _stream(run_id: str, graph_input) -> StreamingResponse:
    """Send events as newline-delimited JSON."""

    def lines() -> Iterator[str]:
        for event in stream_run(run_id, graph_input):
            yield event.model_dump_json(exclude_none=True) + "\n"

    return StreamingResponse(lines(), media_type="application/x-ndjson")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/runs")
def start_run(body: StartRequest) -> StreamingResponse:
    request = HiringRequest(**body.model_dump())
    return _stream(str(uuid.uuid4()), {"request": request})


@app.post("/api/runs/{run_id}/answer")
def answer_run(run_id: str, body: AnswerRequest) -> StreamingResponse:
    if not is_waiting(run_id):
        raise HTTPException(404, "This run is not waiting for an answer. Start again.")
    return _stream(run_id, Command(resume=body.answer))