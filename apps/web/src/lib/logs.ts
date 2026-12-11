import type { LogLine } from "./attachments";

export type { LogLine };
export type Count = { value: string; count: number };
export type Facets = {
  sampled: number;
  service: Count[];
  level: Count[];
  attrs: Record<string, Count[]>;
};

export const LEVELS = ["debug", "info", "warning", "error"];
export const PAGE = 200;
export const TAIL_MS = 2000;
export const MAX_SHOWN = 1000;
export const FACET_SAMPLE = 10_000; // the API counts facets over at most this many lines
/** The URL keys that filter lines; each may repeat. */
export const FILTERS = ["service", "level", "match"] as const;
export type Filter = (typeof FILTERS)[number];

/** Where a page starts: the API's ``before`` and ``after`` take a line's time and id. */
export const cursor = (line: LogLine) => `${line.time},${line.id}`;

/** The page's filters as the API's query string, from ``since`` to ``until`` when given. */
export function filterQuery(params: URLSearchParams, since: string, until?: string) {
  const query = new URLSearchParams({ since });
  if (until) query.set("until", until);
  for (const key of FILTERS) for (const value of params.getAll(key)) query.append(key, value);
  const text = params.get("q");
  if (text) query.set("q", text);
  return query;
}

/** A facet value clicked: off if it was on, else on. An attribute holds one value at a time,
 * since lines must carry every ``match`` given. */
export function toggleFilter(filter: Filter, values: string[], value: string): string[] {
  if (values.includes(value)) return values.filter((v) => v !== value);
  const key = value.slice(0, value.indexOf("=") + 1);
  return [...values.filter((v) => filter !== "match" || !v.startsWith(key)), value];
}

/** Newer lines on top of those shown, none twice, keeping the newest ``MAX_SHOWN``. */
export function mergeTail(shown: LogLine[], newer: LogLine[]): LogLine[] {
  const seen = new Set(shown.map((line) => line.id));
  return [...newer.filter((line) => !seen.has(line.id)), ...shown].slice(0, MAX_SHOWN);
}

/** An older page below those shown, none twice. */
export function appendOlder(shown: LogLine[], older: LogLine[]): LogLine[] {
  const seen = new Set(shown.map((line) => line.id));
  return [...shown, ...older.filter((line) => !seen.has(line.id))];
}

/** Each level's colour token in the volume chart: status inks for the two that need action. */
export const LEVEL_COLOR: Record<string, string> = {
  error: "--color-error",
  warning: "--color-warn",
  info: "--series-1",
  debug: "--color-muted",
};
