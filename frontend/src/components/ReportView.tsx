"use client";

import type { Confidence, RunResult } from "@/lib/types";

const BADGE: Record<Confidence, string> = {
  High: "bg-green-100 text-green-800",
  Medium: "bg-amber-100 text-amber-800",
  Low: "bg-red-100 text-red-800",
};

const card = "rounded-xl border border-slate-200 bg-white p-5";

function download(name: string, content: string, type: string) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  URL.revokeObjectURL(url);
}

export function ReportView({ result }: { result: RunResult }) {
  const { brief, evidence, markdown } = result;
  const { recommendations: rec } = brief;

  return (
    <div className="space-y-4">
      <section className={card}>
        <span className="rounded-full bg-indigo-100 px-3 py-1 text-sm font-semibold text-indigo-800">
          {brief.outlook}
        </span>
        <p className="mt-3">{brief.summary}</p>
        <p className="mt-2 text-sm text-slate-500">{brief.outlook_reason}</p>
      </section>

      <section className={card}>
        <h2 className="mb-3 font-semibold">Insights</h2>
        <ul className="space-y-3">
          {brief.insights.map((insight, index) => (
            <li key={index}>
              <span className={`mr-2 rounded px-2 py-0.5 text-xs font-semibold ${BADGE[insight.confidence]}`}>
                {insight.confidence}
              </span>
              <span className="text-xs text-slate-500">
                {insight.topic} · {insight.posting_count} postings
              </span>
              <p>{insight.finding}</p>
            </li>
          ))}
        </ul>
      </section>

      <section className={card}>
        <h2 className="mb-2 font-semibold">Recommendations</h2>
        <p><b>Job title:</b> {rec.job_title}</p>
        <p><b>Salary band:</b> {rec.salary_band}</p>
        <p><b>Top skills:</b> {rec.top_skills.join(", ") || "Not enough data"}</p>
      </section>

      <section className={card}>
        <h2 className="mb-2 font-semibold">Evidence behind the numbers</h2>
        {evidence.map((item) => (
          <details key={item.skill} className="border-t border-slate-100 py-2">
            <summary className="cursor-pointer">{item.skill}: {item.job_count} postings</summary>
            <ul className="mt-2 space-y-1 pl-4 text-sm">
              {item.jobs.map((job, index) => (
                <li key={index}>
                  <a className="text-indigo-700 underline" href={job.url} target="_blank" rel="noreferrer">
                    {job.title}
                  </a>{" "}
                  | {job.company ?? "Unknown employer"}
                </li>
              ))}
            </ul>
          </details>
        ))}
      </section>

      <section className={`${card} text-sm text-slate-600`}>
        <h2 className="mb-2 font-semibold">Run notes</h2>
        <ul className="list-disc pl-5">
          {brief.run_notes.map((note, index) => (
            <li key={index}>{note}</li>
          ))}
        </ul>
      </section>

      <div className="flex flex-wrap gap-3">
        <button className="rounded-lg border border-slate-300 bg-white px-4 py-2"
          onClick={() => download("brief.md", markdown, "text/markdown")}>
          Download Markdown
        </button>
        <button className="rounded-lg border border-slate-300 bg-white px-4 py-2"
          onClick={() => download("brief.json", JSON.stringify(brief, null, 2), "application/json")}>
          Download JSON
        </button>
      </div>
    </div>
  );
}
