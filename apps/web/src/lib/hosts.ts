import type { Point } from "@/app/telemetry/chart";
import type { LogLine } from "./attachments";

export type Health = "ok" | "warning" | "critical" | "down";

export type HostSummary = {
  name: string;
  status: Health;
  reasons: string[];
  last_seen: string;
  attrs: Record<string, string | number | boolean>;
  latest: Partial<Record<string, number>>;
  sparklines: Partial<Record<string, Point[]>>;
};

export type Series = {
  metric: string;
  attrs: Record<string, string>;
  points: Point[];
};

export type HostAlert = {
  id: string;
  rule: string;
  metric: string;
  severity: string;
  state: "draft" | "raised";
  incident_id: string | null;
  last_fired_at: string;
};

export type HostDetail = HostSummary & {
  first_seen: string;
  series: Series[];
  alerts: HostAlert[];
  logs: LogLine[] | null;
};

export const HEALTH: Record<Health, { label: string; rank: number }> = {
  ok: { label: "Healthy", rank: 0 },
  warning: { label: "Warning", rank: 1 },
  critical: { label: "Critical", rank: 2 },
  down: { label: "Down", rank: 3 },
};

/** Each metric's name for people and how its values read. */
export const METRICS: Record<
  string,
  { label: string; unit: "percent" | "bytes/s" | "seconds" | "" }
> = {
  cpu_percent: { label: "CPU", unit: "percent" },
  memory_percent: { label: "Memory", unit: "percent" },
  swap_percent: { label: "Swap", unit: "percent" },
  disk_percent: { label: "Disk", unit: "percent" },
  filesystem_used_percent: { label: "Filesystem used", unit: "percent" },
  load1: { label: "Load, 1 minute", unit: "" },
  load5: { label: "Load, 5 minutes", unit: "" },
  load15: { label: "Load, 15 minutes", unit: "" },
  net_sent_bytes_per_s: { label: "Network sent", unit: "bytes/s" },
  net_recv_bytes_per_s: { label: "Network received", unit: "bytes/s" },
  interface_sent_bytes_per_s: { label: "Sent", unit: "bytes/s" },
  interface_recv_bytes_per_s: { label: "Received", unit: "bytes/s" },
  process_count: { label: "Processes", unit: "" },
  uptime_seconds: { label: "Uptime", unit: "seconds" },
};

/** The detail page's chart groups, in order; a metric in none of them is not charted. */
export const GROUPS: [string, string[]][] = [
  ["CPU and load", ["cpu_percent", "load1", "load5", "load15"]],
  ["Memory", ["memory_percent", "swap_percent"]],
  ["Disks", ["disk_percent", "filesystem_used_percent"]],
  [
    "Network",
    [
      "net_sent_bytes_per_s",
      "net_recv_bytes_per_s",
      "interface_sent_bytes_per_s",
      "interface_recv_bytes_per_s",
    ],
  ],
  ["System", ["process_count"]],
];

const BYTES = ["B", "KB", "MB", "GB", "TB"];

export function bytes(value: number): string {
  let size = value;
  let unit = 0;
  while (Math.abs(size) >= 1024 && unit < BYTES.length - 1) {
    size /= 1024;
    unit += 1;
  }
  return `${size.toFixed(unit === 0 ? 0 : 1)} ${BYTES[unit]}`;
}

export function duration(seconds: number): string {
  const days = Math.floor(seconds / 86400);
  const hours = Math.floor((seconds % 86400) / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  if (days) return `${days} d ${hours} h`;
  if (hours) return `${hours} h ${minutes} min`;
  return `${minutes} min`;
}

/** A reading as it should read, from the metric's unit; "–" when there is none. */
export function reading(metric: string, value: number | undefined): string {
  if (value === undefined) return "–";
  switch (METRICS[metric]?.unit) {
    case "percent":
      return `${value.toFixed(1)}%`;
    case "bytes/s":
      return `${bytes(value)}/s`;
    case "seconds":
      return duration(value);
    default:
      return Number.isInteger(value) ? String(value) : value.toFixed(2);
  }
}

/** A series' name: its metric, plus its own labels such as the mountpoint or interface. */
export function seriesName(series: {
  metric: string;
  attrs: Record<string, string>;
}): string {
  const label = METRICS[series.metric]?.label ?? series.metric;
  const labels = Object.values(series.attrs);
  return labels.length ? `${label}, ${labels.join(", ")}` : label;
}

export type SortKey =
  | "name"
  | "status"
  | "cpu_percent"
  | "memory_percent"
  | "disk_percent"
  | "load1"
  | "uptime_seconds"
  | "last_seen";

const names = new Intl.Collator(undefined, {
  numeric: true,
  sensitivity: "base",
});

/** Hosts sorted by one column; missing readings sort last either way, and ties keep name order. */
export function sortHosts(
  hosts: HostSummary[],
  key: SortKey,
  ascending: boolean,
): HostSummary[] {
  const factor = ascending ? 1 : -1;
  const value = (host: HostSummary): number | undefined =>
    key === "status"
      ? HEALTH[host.status].rank
      : key === "last_seen"
        ? Date.parse(host.last_seen)
        : host.latest[key];
  return [...hosts].sort((a, b) => {
    if (key === "name") return factor * names.compare(a.name, b.name);
    const [x, y] = [value(a), value(b)];
    if (x === undefined || y === undefined) {
      return x === y ? names.compare(a.name, b.name) : x === undefined ? 1 : -1;
    }
    return factor * (x - y) || names.compare(a.name, b.name);
  });
}

/** Whether a host matches the filter text: by name or any inventory value, case-insensitively. */
export function matches(host: HostSummary, filter: string): boolean {
  const wanted = filter.trim().toLowerCase();
  if (!wanted) return true;
  return [host.name, ...Object.values(host.attrs).map(String)].some((v) =>
    v.toLowerCase().includes(wanted),
  );
}
