import type { Point } from "@/app/telemetry/chart";

/** An alert and the metric points frozen when it first fired. */
export type FiredAlert = {
  rule: string;
  kind: "threshold" | "anomaly";
  metric: string;
  attrs: Record<string, string | number | boolean>; // the series that fired, e.g. its host.name
  comparator: "above" | "below" | "either";
  threshold: number | null; // null for an anomaly rule: it learns the range instead
  breach_started_at: string;
  last_fired_at: string;
  fire_count: number;
  snapshot: Point[];
};

export type Draft = FiredAlert & { id: string; service: string; severity: string };

const LEFT = { above: "rose well above", below: "fell well below", either: "moved well outside" };

/** What the alert saw, in words, so it reads the same without the chart. */
export function describe(alert: FiredAlert, service: string): string {
  const since = new Date(alert.breach_started_at).toLocaleString();
  const latest = alert.snapshot.at(-1)?.value;
  const times = alert.fire_count === 1 ? "once" : `${alert.fire_count} times`;
  const host = alert.attrs["host.name"];
  return (
    `${alert.metric} on ${service}${host === undefined ? "" : ` (host ${host})`} ${
      alert.threshold === null
        ? `${LEFT[alert.comparator]} its usual range`
        : `was ${alert.comparator} ${alert.threshold}`
    } from ${since}` +
    `${latest === undefined ? "" : `, latest ${latest}`}. The alert "${alert.rule}" fired ${times}.`
  );
}
