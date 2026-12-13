import type { HiringRequest, RunEvent } from "./types";

// Empty in development (requests are proxied); the Render URL in production.
const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "";

async function streamEvents(path: string, body: unknown, onEvent: (event: RunEvent) => void) {
  const response = await fetch(`${BASE_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!response.ok || !response.body) {
    if (response.status === 404) throw new Error("This run has expired. Please start again.");
    if (response.status === 422) throw new Error("Please check your inputs.");
    throw new Error("The server could not be reached. Please try again.");
  }

  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  let finished = false;

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += value;
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? ""; // keep the unfinished line
    for (const line of lines.filter(Boolean)) {
      const event = JSON.parse(line) as RunEvent;
      if (event.type !== "step") finished = true;
      onEvent(event);
    }
  }

  if (!finished) throw new Error("The connection dropped. Please try again.");
}

export const startRun = (request: HiringRequest, onEvent: (event: RunEvent) => void) =>
  streamEvents("/api/runs", request, onEvent);

export const answerRun = (runId: string, answer: string, onEvent: (event: RunEvent) => void) =>
  streamEvents(`/api/runs/${runId}/answer`, { answer }, onEvent);