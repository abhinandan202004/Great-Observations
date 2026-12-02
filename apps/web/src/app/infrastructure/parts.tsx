import type { Point } from "@/app/telemetry/chart";
import { HEALTH, type Health } from "@/lib/hosts";

/** The health in words; the colour only repeats what the word says. */
export function HealthBadge({ status }: { status: Health }) {
  return (
    <span className="health" data-health={status}>
      {HEALTH[status].label}
    </span>
  );
}

/** A trend line beside a reading. Decorative: the reading next to it carries the value.
 * ``ceiling`` pins the scale (100 for percentages) so a flat 2% does not fill the box. */
export function Sparkline({
  points,
  ceiling,
}: {
  points: Point[] | undefined;
  ceiling?: number;
}) {
  if (!points || points.length < 2) return null;
  const values = points.map((p) => p.value);
  const top = ceiling ?? Math.max(...values);
  const bottom = ceiling === undefined ? Math.min(...values) : 0;
  const span = top - bottom || 1;
  const coords = values
    .map(
      (v, i) =>
        `${((i / (values.length - 1)) * 100).toFixed(1)},${(22 - ((v - bottom) / span) * 20).toFixed(1)}`,
    )
    .join(" ");
  return (
    <svg
      className="sparkline"
      viewBox="0 0 100 24"
      preserveAspectRatio="none"
      aria-hidden="true"
      focusable="false"
    >
      <polyline points={coords} vectorEffect="non-scaling-stroke" />
    </svg>
  );
}
