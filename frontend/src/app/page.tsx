"use client";

import { useState } from "react";
import { ProgressList } from "@/components/ProgressList";
import { QuestionsForm } from "@/components/QuestionsForm";
import { ReportView } from "@/components/ReportView";
import { RequestForm } from "@/components/RequestForm";
import { answerRun, startRun } from "@/lib/api";
import type { HiringRequest, RunEvent, RunResult } from "@/lib/types";

export default function Home() {
  const [busy, setBusy] = useState(false);
  const [steps, setSteps] = useState<string[]>([]);
  const [pause, setPause] = useState<{ runId: string; questions: string[] } | null>(null);
  const [result, setResult] = useState<RunResult | null>(null);
  const [error, setError] = useState("");

  function handle(event: RunEvent) {
    if (event.type === "step") setSteps((all) => [...all, event.message]);
    if (event.type === "questions") setPause({ runId: event.run_id, questions: event.questions });
    if (event.type === "result") setResult(event);
    if (event.type === "error") setError(event.message);
  }

  async function run(action: () => Promise<void>) {
    setBusy(true);
    setError("");
    setPause(null);
    try {
      await action();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Something went wrong.");
    } finally {
      setBusy(false);
    }
  }

  function start(request: HiringRequest) {
    setSteps([]);
    setResult(null);
    run(() => startRun(request, handle));
  }

  return (
    <main className="mx-auto max-w-3xl space-y-4 px-4 py-10">
      <header>
        <h1 className="text-3xl font-bold">Talent Market Scout</h1>
        <p className="text-slate-600">Evidence-backed market briefs from real job postings.</p>
      </header>
      <RequestForm disabled={busy} onSubmit={start} />
      <ProgressList steps={steps} busy={busy} />
      {pause && (
        <QuestionsForm
          questions={pause.questions}
          onAnswer={(answer) => run(() => answerRun(pause.runId, answer, handle))}
        />
      )}
      {error && <p role="alert" className="rounded-lg bg-red-50 p-4 text-red-800">{error}</p>}
      {result && <ReportView result={result} />}
      <footer className="pt-4 text-center text-sm text-slate-500">
        Job data from{" "}
        <a className="underline" href="https://www.adzuna.com" target="_blank" rel="noreferrer">Adzuna</a>
      </footer>
    </main>
  );
}