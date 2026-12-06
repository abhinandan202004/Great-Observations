import { fromCompact, type Query, toCompact } from "./explore";

/** Saved dashboards: panels of explorer queries, in display order. */

export type PanelKind = "line" | "area" | "bar" | "stat" | "gauge" | "table";
export const PANEL_KINDS: [PanelKind, string][] = [
  ["line", "Line"],
  ["area", "Area"],
  ["bar", "Bar"],
  ["stat", "Stat: the latest value"],
  ["gauge", "Gauge: the latest value against a maximum"],
  ["table", "Table: latest, lowest and highest"],
];
export const MAX_PANELS = 24;

export type Panel = { title: string; kind: PanelKind; max?: number; queries: Query[] };
export type Summary = {
  id: string;
  title: string;
  owner: string | null; // null for a prebuilt dashboard
  can_edit: boolean;
  updated_at: string;
};
export type Dashboard = Summary & { panels: Panel[] };

/** A panel as the API and an exported file hold it: queries in their compact form. */
type Stored = Omit<Panel, "queries"> & { queries: Record<string, unknown>[] };
export type StoredDashboard = Omit<Dashboard, "panels"> & { panels: Stored[] };

export const fromStored = (dashboard: StoredDashboard): Dashboard => ({
  ...dashboard,
  panels: dashboard.panels.map((p) => ({ ...p, queries: p.queries.map(fromCompact) })),
});

export const toStored = (panel: Panel): Stored => ({
  title: panel.title,
  kind: panel.kind,
  ...(panel.kind === "gauge" ? { max: panel.max ?? 100 } : {}),
  queries: panel.queries.map(toCompact),
});

/** What the API takes to save a dashboard, which is also what Export writes. */
export const body = (title: string, panels: Panel[]) => ({
  title,
  panels: panels.map(toStored),
});

/** A file from Export, checked only for its shape: the API checks each panel when it is saved. */
export function imported(text: string): { title: string; panels: Stored[] } {
  const found = JSON.parse(text) as unknown;
  if (
    typeof found !== "object" ||
    found === null ||
    typeof (found as { title?: unknown }).title !== "string" ||
    !Array.isArray((found as { panels?: unknown }).panels)
  ) {
    throw new Error("This file is not an exported InfraWatch dashboard.");
  }
  return found as { title: string; panels: Stored[] };
}

export const VARIABLES = ["service", "host"] as const;
export type Variable = (typeof VARIABLES)[number];
export type Values = Partial<Record<Variable, string>>;
const USE = /\$(service|host)\b/g;

/** The variables a dashboard's queries use, in a fixed order. */
export function variablesOf(panels: Panel[]): Variable[] {
  const used = new Set(
    panels.flatMap((p) =>
      p.queries.flatMap((q) => [...`${q.service} ${q.filter}`.matchAll(USE)].map((m) => m[1])),
    ),
  );
  return VARIABLES.filter((name) => used.has(name));
}

/** The query with each variable replaced by its chosen value; an unset one stays as written. */
export function substitute(query: Query, values: Values): Query {
  const fill = (text: string) =>
    text.replace(USE, (whole, name: Variable) => values[name] ?? whole);
  return { ...query, service: fill(query.service), filter: fill(query.filter) };
}
