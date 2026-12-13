import type { Slo } from "./slo-form";

/** The budget left as words and a meter; the words carry it, the meter is a glance. */
export function BudgetMeter({ slo }: { slo: Slo }) {
  const left = slo.budget_left;
  return (
    <>
      {left < 0 ? `Overspent by ${-left}%` : `${left}%`}
      <br />
      <meter
        min={0}
        max={100}
        low={25}
        high={50}
        optimum={100}
        value={Math.max(left, 0)}
        aria-label={`Error budget left for ${slo.name}`}
      />
    </>
  );
}
