import type { Point } from "@/app/chart";

export type Figures = {
  name: string;
  requests: number;
  rate: number;
  error_percent: number;
  p50_ms: number;
  p95_ms: number;
  p99_ms: number;
  apdex: number;
};
export type Cell = { time: string; band: number; count: number };
export type ServiceDetail = {
  service: Figures;
  operations: Figures[];
  step_seconds: number;
  rate: Point[];
  errors: Point[];
  p95: Point[];
  bands: number[];
  heatmap: Cell[];
};
export type MapNode = { name: string; kind: "service" | "database"; rate: number; error_percent: number };
export type MapEdge = { source: string; target: string; rate: number; error_percent: number };
export type ServiceMap = { nodes: MapNode[]; edges: MapEdge[] };

/** Apdex in the words of its standard bands, so the score never rests on colour. */
export function apdexWord(score: number): string {
  if (score >= 0.94) return "excellent";
  if (score >= 0.85) return "good";
  if (score >= 0.7) return "fair";
  if (score >= 0.5) return "poor";
  return "unacceptable";
}

/** How worrying an error rate is, as a status ink and a word. */
export function errorState(percent: number): { token: string; word: string } {
  if (percent >= 5) return { token: "--color-error", word: "failing" };
  if (percent >= 1) return { token: "--color-warn", word: "degraded" };
  return { token: "--color-success", word: "healthy" };
}

/** A heatmap band's name: under the first edge, between two, or over the last. */
export function bandLabel(bands: number[], band: number): string {
  if (band === 0) return `under ${bands[0]} ms`;
  if (band >= bands.length) return `over ${bands.at(-1)!.toLocaleString()} ms`;
  return `${bands[band - 1].toLocaleString()} to ${bands[band].toLocaleString()} ms`;
}

/** Requests per second as people read them. */
export const perSecond = (rate: number) =>
  `${rate < 10 ? rate.toFixed(2) : Math.round(rate).toLocaleString()}/s`;
