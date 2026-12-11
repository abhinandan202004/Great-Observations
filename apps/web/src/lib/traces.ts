import type { LogLine } from "./logs";

export type TraceSummary = {
  trace_id: string;
  start: string;
  duration_ms: number;
  spans: number;
  errors: boolean;
  service: string;
  operation: string;
  services: string[];
};

export type Span = {
  span_id: string;
  parent_span_id: string | null;
  service: string;
  name: string;
  kind: string;
  start: string;
  duration_ms: number;
  status: string;
  status_message: string | null;
  attrs: Record<string, unknown>;
  events: { name: string; time: string; attrs: Record<string, unknown> }[];
};

export type Trace = { trace_id: string; spans: Span[]; logs: LogLine[] | null };

/** A span placed in the waterfall: its depth in the tree, and where its bar sits as a
 * percentage of the whole trace. */
export type Placed = Span & { depth: number; offset: number; width: number };

/** The spans in tree order, each parent before its children, children by start. A span whose
 * parent never arrived is drawn as a root, so nothing is lost. */
export function waterfall(spans: Span[]): Placed[] {
  if (!spans.length) return [];
  const start = (s: Span) => Date.parse(s.start);
  const begin = Math.min(...spans.map(start));
  const end = Math.max(...spans.map((s) => start(s) + s.duration_ms));
  const total = Math.max(end - begin, 1e-3);
  const ids = new Set(spans.map((s) => s.span_id));
  const children = new Map<string | null, Span[]>();
  for (const span of spans) {
    const parent = span.parent_span_id && ids.has(span.parent_span_id) ? span.parent_span_id : null;
    children.set(parent, [...(children.get(parent) ?? []), span]);
  }
  const placed: Placed[] = [];
  const visit = (parent: string | null, depth: number) => {
    const level = [...(children.get(parent) ?? [])].sort((a, b) => start(a) - start(b));
    for (const span of level) {
      placed.push({
        ...span,
        depth,
        offset: ((start(span) - begin) / total) * 100,
        width: (span.duration_ms / total) * 100,
      });
      visit(span.span_id, depth + 1);
    }
  };
  visit(null, 0);
  return placed;
}

/** Milliseconds as people read them: whole below 10 s, one decimal under 10 ms. */
export function ms(value: number): string {
  if (value >= 10_000) return `${(value / 1000).toFixed(1)} s`;
  return `${value < 10 ? value.toFixed(1) : Math.round(value).toLocaleString()} ms`;
}
