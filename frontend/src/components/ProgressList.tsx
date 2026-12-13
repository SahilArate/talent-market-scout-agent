export function ProgressList({ steps, busy }: { steps: string[]; busy: boolean }) {
  if (steps.length === 0 && !busy) return null;
  return (
    <ol className="space-y-1 rounded-xl border border-slate-200 bg-white p-5 text-sm" aria-live="polite">
      {steps.map((step, index) => (
        <li key={index}>✅ {step}</li>
      ))}
      {busy && <li className="animate-pulse text-slate-500">Working on the next step...</li>}
    </ol>
  );
}