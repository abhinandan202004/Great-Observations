/** Time ranges kept in the URL: ``from`` and ``to`` are ``now``, ``now-<n><s|m|h|d>`` or an
 * ISO time, so any view can be shared and reloads to the same window. */

export const RANGES = [
  ["now-5m", "Last 5 minutes"],
  ["now-15m", "Last 15 minutes"],
  ["now-1h", "Last hour"],
  ["now-6h", "Last 6 hours"],
  ["now-24h", "Last 24 hours"],
  ["now-7d", "Last 7 days"],
  ["now-30d", "Last 30 days"],
] as const;

export const REFRESHES = [
  ["off", "Off"],
  ["5s", "Every 5 s"],
  ["30s", "Every 30 s"],
  ["1m", "Every minute"],
] as const;

const UNIT_MS = { s: 1000, m: 60_000, h: 3_600_000, d: 86_400_000 } as const;
const RELATIVE = /^now-(\d+)([smhd])$/;

export type Window = { from: string; to: string; refresh: string };

/** The moment a range end names, or null when it names none. */
export function resolve(value: string, now: number): Date | null {
  if (value === "now") return new Date(now);
  const relative = RELATIVE.exec(value);
  if (relative) {
    return new Date(
      now - Number(relative[1]) * UNIT_MS[relative[2] as keyof typeof UNIT_MS],
    );
  }
  // Only full ISO times: Date.parse would also take "5" or "May".
  if (!/^\d{4}-\d{2}-\d{2}T/.test(value)) return null;
  const time = Date.parse(value);
  return Number.isNaN(time) ? null : new Date(time);
}

/** The window the URL asks for; anything unreadable or backwards falls back to ``fallback``. */
export function readWindow(
  params: URLSearchParams,
  now: number,
  fallback = "now-1h",
): Window {
  const from = params.get("from") ?? fallback;
  const to = params.get("to") ?? "now";
  const start = resolve(from, now);
  const end = resolve(to, now);
  const refresh = params.get("refresh") ?? "off";
  const known = REFRESHES.some(([value]) => value === refresh);
  if (!start || !end || start >= end)
    return { from: fallback, to: "now", refresh: known ? refresh : "off" };
  return { from, to, refresh: known ? refresh : "off" };
}

/** Milliseconds between refreshes, or null when refreshing is off. */
export function refreshMs(refresh: string): number | null {
  const match = /^(\d+)([smhd])$/.exec(refresh);
  return match
    ? Number(match[1]) * UNIT_MS[match[2] as keyof typeof UNIT_MS]
    : null;
}

/** A relative window ending now is one of the named ranges; anything else is a custom range. */
export function namedRange(window: Window): string | null {
  return window.to === "now" && RANGES.some(([value]) => value === window.from)
    ? window.from
    : null;
}

/** The value a ``datetime-local`` input shows for this moment, in the viewer's time zone. */
export function toLocalInput(date: Date): string {
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60_000);
  return local.toISOString().slice(0, 16);
}
