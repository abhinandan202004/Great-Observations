import type { Point } from "@/app/chart";
import { reading } from "./hosts";

/** The explorer's queries, kept in the URL as one ``q`` parameter each. */

export type Agg = "avg" | "min" | "max" | "sum" | "count" | "p95";
export const AGGS: [Agg, string][] = [
  ["avg", "Average"],
  ["min", "Minimum"],
  ["max", "Maximum"],
  ["sum", "Sum"],
  ["count", "Sample count"],
  ["p95", "95th percentile"],
];
export const MAX_QUERIES = 5;
/** The reference palette's eight series colours; more series are listed but not drawn. */
export const MAX_PLOTTED = 8;

export type Query = {
  service: string;
  metric: string;
  agg: Agg;
  rate: boolean;
  groupBy: string;
  filter: string; // "key=value", or "" for every series
};
export type Series = { labels: Record<string, string>; points: Point[] };

export const blank = (service = ""): Query => ({
  service,
  metric: "",
  agg: "avg",
  rate: false,
  groupBy: "",
  filter: "",
});

const isAgg = (value: unknown): value is Agg =>
  AGGS.some(([agg]) => agg === value);
const text = (value: unknown) =>
  typeof value === "string" ? value.slice(0, 200) : "";

/** A query from its compact form, as a link or a dashboard stores it. */
export function fromCompact(q: Record<string, unknown>): Query {
  return {
    service: text(q.s),
    metric: text(q.m),
    agg: isAgg(q.a) ? q.a : "avg",
    rate: q.r === 1,
    groupBy: text(q.g),
    filter: text(q.f),
  };
}

/** The compact form, leaving out the defaults to keep links short. */
export function toCompact(query: Query): Record<string, string | number> {
  return {
    s: query.service,
    m: query.metric,
    ...(query.agg === "avg" ? {} : { a: query.agg }),
    ...(query.rate ? { r: 1 } : {}),
    ...(query.groupBy ? { g: query.groupBy } : {}),
    ...(query.filter ? { f: query.filter } : {}),
  };
}

/** The queries a link holds; a malformed one is skipped rather than breaking the page. */
export function readQueries(params: URLSearchParams): Query[] {
  return params
    .getAll("q")
    .slice(0, MAX_QUERIES)
    .flatMap((raw) => {
      try {
        return [fromCompact(JSON.parse(raw) as Record<string, unknown>)];
      } catch {
        return [];
      }
    });
}

/** One query as its ``q`` value. */
export const writeQuery = (query: Query) => JSON.stringify(toCompact(query));

export const ready = (query: Query) => Boolean(query.service && query.metric);

/** The API path that answers a query over ``from`` to ``to``. */
export function queryPath(query: Query, from: string, to: string): string {
  const params = new URLSearchParams({
    service: query.service,
    metric: query.metric,
    from,
    to,
    agg: query.agg,
  });
  if (query.rate) params.set("rate", "true");
  if (query.groupBy) params.set("group_by", query.groupBy);
  if (query.filter) params.set("match", query.filter);
  return `/query/metrics?${params}`;
}

/** A series' name: its metric and labels, then how it was aggregated when not the default. */
export function seriesName(
  query: Query,
  labels: Record<string, string>,
): string {
  const how = AGGS.find(([agg]) => agg === query.agg)![1].toLowerCase();
  return [
    query.metric,
    ...Object.values(labels),
    query.agg === "avg" ? "" : `(${how})`,
    query.rate ? "per second" : "",
  ]
    .filter(Boolean)
    .join(" ");
}

/** A value in the query's unit: counts and rates are plain numbers, the rest the metric's. */
export function formatValue(query: Query, value: number | undefined): string {
  if (value === undefined) return "–";
  if (query.rate)
    return `${value.toLocaleString(undefined, { maximumFractionDigits: 2 })}/s`;
  if (query.agg === "count") return value.toLocaleString();
  return reading(query.metric, value);
}

/** The series colour for the n-th series (from 0), fixed by order; null past the palette. */
export const seriesColor = (index: number) =>
  index < MAX_PLOTTED ? `--series-${index + 1}` : null;
