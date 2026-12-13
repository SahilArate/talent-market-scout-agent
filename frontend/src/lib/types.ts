export type Confidence = "High" | "Medium" | "Low";

export interface HiringRequest {
  role: string;
  location: string;
  country?: string;
  currency?: string;
  seniority?: string;
  work_mode?: string;
}

export interface Insight {
  topic: "demand" | "compensation" | "skills";
  finding: string;
  confidence: Confidence;
  posting_count: number;
}

export interface MarketBrief {
  summary: string;
  insights: Insight[];
  recommendations: { job_title: string; salary_band: string; top_skills: string[] };
  outlook: "Favourable" | "Competitive" | "Hard to fill";
  outlook_reason: string;
  run_notes: string[];
}

export interface SkillEvidence {
  skill: string;
  job_count: number;
  jobs: { title: string; company?: string; url?: string }[];
}

/** One line of the progress stream. */
export type RunEvent =
  | { type: "step"; run_id: string; message: string }
  | { type: "questions"; run_id: string; questions: string[] }
  | { type: "result"; run_id: string; brief: MarketBrief; markdown: string; evidence: SkillEvidence[] }
  | { type: "error"; run_id: string; message: string };

export type RunResult = Extract<RunEvent, { type: "result" }>;