"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { getJson } from "@/lib/api";
import { SeriesChart } from "../../chart";
import { BudgetMeter } from "../budget";
import type { SloDetail } from "../slo-form";

export function SloView() {
  const { id } = useParams<{ id: string }>();
  const [slo, setSlo] = useState<SloDetail | null>(null);
  const [message, setMessage] = useState("");

  useEffect(() => {
    getJson<SloDetail>(`/slos/${id}`)
      .then(setSlo)
      .catch((reason) => setMessage(String(reason)));
  }, [id]);

  if (slo === null) {
    return (
      <main className="shell wide" data-theme="ops">
        <h1>SLO</h1>
        <p role="status">{message || "Loading…"}</p>
      </main>
    );
  }
  const span = `the last ${slo.window_days} days`;
  const allowed = Number((100 - slo.target).toFixed(3));
  return (
    <main className="shell wide" data-theme="ops">
      <p>
        <Link href="/slos">All SLOs</Link>
      </p>
      <h1>{slo.name}</h1>
      <p>{slo.objective}.</p>
      <ul className="stats" aria-label={`${slo.name} over ${span}`}>
        <li>
          <strong>{slo.attainment === null ? "—" : `${slo.attainment}%`}</strong>{" "}
          {slo.attainment === null ? "no events yet" : "good"}
        </li>
        <li>
          <strong>{slo.burn_1h}×</strong> burn over the last hour, where 1× spends the budget over
          the window
        </li>
        <li>
          <strong>{slo.state}</strong>
        </li>
      </ul>
      <p>
        Error budget left: <BudgetMeter slo={slo} />
      </p>
      <p>
        {slo.kind === "uptime" ? (
          <Link href="/uptime">Uptime check {slo.check}</Link>
        ) : (
          <Link href={`/services/${encodeURIComponent(slo.service)}`}>Service {slo.service}</Link>
        )}
      </p>
      <p>
        {slo.alert
          ? `Its alert fires at ${slo.severity} when the budget burns fast.`
          : "Its alert is off."}
      </p>

      <section className="panel" aria-labelledby="budget-chart">
        <h2 id="budget-chart">Error budget left</h2>
        <SeriesChart
          label={`Area chart of the error budget left for ${slo.name}, in percent, hourly over ${span}.`}
          kind="area"
          lines={[{ name: "Budget left (%)", points: slo.budget_hourly, color: "--series-1" }]}
        />
      </section>
      <section className="panel" aria-labelledby="failed-chart">
        <h2 id="failed-chart">Failed events per hour</h2>
        <SeriesChart
          label={`Line chart of the share of failed events for ${slo.name}, in percent, per hour over ${span}, against the ${allowed}% the target allows.`}
          lines={[
            {
              name: "Failed (%)",
              points: slo.attainment_hourly.map((p) => ({ time: p.time, value: 100 - p.value })),
              color: "--series-1",
            },
            {
              // Flat at the budget's share: an hour above it spent more than its part.
              name: "Allowed (%)",
              points: slo.attainment_hourly.map((p) => ({ time: p.time, value: allowed })),
              color: "--series-2",
            },
          ]}
        />
      </section>
    </main>
  );
}
