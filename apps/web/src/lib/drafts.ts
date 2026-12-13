import type { Point } from "@/app/chart";

/** An alert and the metric points frozen when it first fired. */
export type FiredAlert = {
  rule: string;
  kind: "threshold" | "anomaly" | "absence" | "log" | "slo";
  metric: string;
  attrs: Record<string, string | number | boolean>; // the series that fired, e.g. its host.name
  comparator: "above" | "below" | "either";
  threshold: number | null; // null for anomaly and absence rules; a line count for log rules
  breach_started_at: string;
  last_fired_at: string;
  fire_count: number;
  snapshot: Point[];
};

export type Draft = FiredAlert & {
  id: string;
  service: string;
  severity: string;
  silenced?: boolean; // a silence covered it when it fired, so it paged no one
};

const LEFT = { above: "rose well above", below: "fell well below", either: "moved well outside" };

/** What the alert saw, in words, so it reads the same without the chart. */
export function describe(alert: FiredAlert, service: string): string {
  const since = new Date(alert.breach_started_at).toLocaleString();
  const latest = alert.snapshot.at(-1)?.value;
  const times = alert.fire_count === 1 ? "once" : `${alert.fire_count} times`;
  const host = alert.attrs["host.name"];
  const what = `${alert.metric} on ${service}${host === undefined ? "" : ` (host ${host})`}`;
  const fired = `The alert "${alert.rule}" fired ${times}.`;
  const last = latest === undefined ? "" : `, latest ${latest}`;
  if (alert.kind === "absence") return `${what} stopped reporting at ${since}. ${fired}`;
  if (alert.kind === "slo") {
    // The snapshot holds the burn over the alert's limit, so 1 is the line it fires above.
    const pace = latest === undefined ? "" : `, latest ${latest.toFixed(1)}× the limit`;
    return `${service}'s error budget burned faster than allowed from ${since}${pace}. ${fired}`;
  }
  if (alert.kind === "log") {
    const lines = `more than ${alert.threshold} matching lines`;
    return `${service} logged ${lines} in its window from ${since}${last}. ${fired}`;
  }
  const crossed =
    alert.threshold === null
      ? `${LEFT[alert.comparator]} its usual range`
      : `was ${alert.comparator} ${alert.threshold}`;
  return `${what} ${crossed} from ${since}${last}. ${fired}`;
}
