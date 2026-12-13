"use client";

import { useState } from "react";

interface Props {
  questions: string[];
  onAnswer: (answer: string) => void;
}

export function QuestionsForm({ questions, onAnswer }: Props) {
  const [answer, setAnswer] = useState("");

  return (
    <form
      className="space-y-3 rounded-xl border border-amber-300 bg-amber-50 p-5"
      onSubmit={(event) => {
        event.preventDefault();
        if (answer.trim()) onAnswer(answer.trim());
      }}
    >
      <h2 className="font-semibold">The agent needs a little more detail</h2>
      <ul className="list-disc pl-5">
        {questions.map((question) => (
          <li key={question}>{question}</li>
        ))}
      </ul>
      <input className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2"
        aria-label="Your answer" required maxLength={500} value={answer}
        onChange={(e) => setAnswer(e.target.value)} placeholder="Type your answer" />
      <button className="rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white">Continue</button>
    </form>
  );
}