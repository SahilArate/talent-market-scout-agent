"use client";

import { useState } from "react";
import type { HiringRequest } from "@/lib/types";

const COUNTRIES = ["at", "au", "be", "br", "ca", "ch", "de", "es", "fr", "gb",
  "in", "it", "mx", "nl", "nz", "pl", "sg", "us", "za"];
const SENIORITY = ["junior", "mid", "senior", "lead"];
const WORK_MODES = ["onsite", "hybrid", "remote"];

const field = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-slate-900";

interface Props {
  disabled: boolean;
  onSubmit: (request: HiringRequest) => void;
}

export function RequestForm({ disabled, onSubmit }: Props) {
  const [form, setForm] = useState({
    role: "", location: "", country: "", currency: "", seniority: "", work_mode: "",
  });
  const update = (key: keyof typeof form) => (value: string) =>
    setForm((current) => ({ ...current, [key]: value }));

  const select = (label: string, key: keyof typeof form, options: string[], empty = "Any") => (
    <label className="text-sm font-medium">
      {label}
      <select className={field} value={form[key]} onChange={(e) => update(key)(e.target.value)}>
        <option value="">{empty}</option>
        {options.map((option) => (
          <option key={option} value={option}>{key === "country" ? option.toUpperCase() : option}</option>
        ))}
      </select>
    </label>
  );

  return (
    <form
      className="grid gap-4 rounded-xl border border-slate-200 bg-white p-5 sm:grid-cols-2"
      onSubmit={(event) => {
        event.preventDefault();
        onSubmit({
          role: form.role.trim(),
          location: form.location.trim(),
          country: form.country || undefined,
          currency: form.currency.trim().toUpperCase() || undefined,
          seniority: form.seniority || undefined,
          work_mode: form.work_mode || undefined,
        });
      }}
    >
      <label className="text-sm font-medium">
        Role
        <input className={field} required minLength={2} maxLength={80} placeholder="Data Analyst"
          value={form.role} onChange={(e) => update("role")(e.target.value)} />
      </label>
      <label className="text-sm font-medium">
        Location
        <input className={field} required minLength={2} maxLength={80} placeholder="Bangalore"
          value={form.location} onChange={(e) => update("location")(e.target.value)} />
      </label>
      {select("Country (optional)", "country", COUNTRIES, "Work it out for me")}
      <label className="text-sm font-medium">
        Currency (optional)
        <input className={field} pattern="[A-Za-z]{3}" title="3-letter code, e.g. INR" placeholder="INR"
          value={form.currency} onChange={(e) => update("currency")(e.target.value)} />
      </label>
      {select("Seniority (optional)", "seniority", SENIORITY)}
      {select("Work mode (optional)", "work_mode", WORK_MODES)}
      <button disabled={disabled}
        className="rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white disabled:opacity-50 sm:col-span-2">
        {disabled ? "Working..." : "Create market brief"}
      </button>
    </form>
  );
}