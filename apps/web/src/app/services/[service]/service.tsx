"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useId, useState } from "react";
import { LatencyHeatmap } from "@/app/apm-charts";
import { SeriesChart } from "@/app/chart";
import { ServiceFlags } from "@/app/service-flags";
import { bounds, TimePicker, useSearch, useWindow } from "@/app/time-picker";
import { getJson } from "@/lib/api";
import { apdexWord, bandLabel, perSecond, type ServiceDetail } from "@/lib/apm";
import { ms, type TraceSummary } from "@/lib/traces";
import { FiguresTable } from "../figures-table";

export function ServiceView() {
  const service = decodeURIComponent(useParams<{ service: string }>().service);
  const id = useId();
  const [params, update] = useSearch();
  const [window, tick] = useWindow(params);
  const [detail, setDetail] = useState<ServiceDetail | null>(null);
  const [slowest, setSlowest] = useState<TraceSummary[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    const { from, to } = bounds(window);
    const range = new URLSearchParams({ since: from, until: to });
    getJson<ServiceDetail>(`/apm/services/${encodeURIComponent(service)}?${range}`)
      .then(async (found) => {
        if (!live) return;
        setDetail(found);
        setError("");
        // The traces slower than this service's p95: where its time goes.
        const slow = new URLSearchParams(range);
        slow.set("service", service);
        slow.set("min_ms", String(found.service.p95_ms));
        slow.set("limit", "10");
        const traces = await getJson<TraceSummary[]>(`/traces?${slow}`);
        if (live) setSlowest([...traces].sort((a, b) => b.duration_ms - a.duration_ms));
      })
      .catch((reason) => live && setError(String(reason)));
    return () => {
      live = false;
    };
  }, [service, window.from, window.to, tick]); // eslint-disable-line react-hooks/exhaustive-deps

  const zoom = (from: Date, to: Date) => update({ from: from.toISOString(), to: to.toISOString() });
  const f = detail?.service;
  const counts = new Map<number, number>();
  for (const cell of detail?.heatmap ?? []) counts.set(cell.band, (counts.get(cell.band) ?? 0) + cell.count);

  return (
    <main className="shell wide" data-theme="ops">
      <p>
        <Link href="/services">All services</Link>
      </p>
      <h1>{service}</h1>
      <TimePicker window={window} update={update} />
      {error && <p role="alert">{error}</p>}
      <ServiceFlags service={service} />
      {f && detail && (
        <>
          <ul className="stats" aria-label={`${service} over the range`}>
            <li>
              <strong>{perSecond(f.rate)}</strong> requests
            </li>
            <li>
              <strong>{f.error_percent}%</strong> errors
            </li>
            <li>
              <strong>{ms(f.p95_ms)}</strong> p95
            </li>
            <li>
              <strong>{f.apdex.toFixed(2)}</strong> Apdex, {apdexWord(f.apdex)}
            </li>
          </ul>
          <p>
            <Link href={`/traces?service=${encodeURIComponent(service)}`}>Traces of {service}</Link>
          </p>

          <div className="panels">
            {(
              [
                ["Requests per second", detail.rate, "--series-1"],
                ["Error percentage", detail.errors, "--color-error"],
                ["p95 latency, ms", detail.p95, "--series-2"],
              ] as const
            ).map(([title, points, color]) => (
              <section key={title} className="panel" aria-label={title}>
                <h2>{title}</h2>
                <SeriesChart
                  label={`Line chart of ${title.toLowerCase()} for ${service}, one point per ${detail.step_seconds} s.`}
                  lines={[{ name: title, points, color }]}
                  onZoom={zoom}
                />
              </section>
            ))}
          </div>

          <section aria-labelledby={`${id}-ops`}>
            <h2 id={`${id}-ops`}>Operations</h2>
            <FiguresTable
              caption={`Each operation ${service} answered`}
              first="Operation"
              rows={detail.operations}
            />
          </section>

          <section aria-labelledby={`${id}-heat`}>
            <h2 id={`${id}-heat`}>Latency</h2>
            <LatencyHeatmap
              label={`Heatmap of ${service}'s requests per time step and duration band; the table below gives each band's count.`}
              cells={detail.heatmap}
              bands={detail.bands}
            />
            <div className="table-wrapper" role="region" aria-labelledby={`${id}-bands`} tabIndex={0}>
              <table>
                <caption id={`${id}-bands`}>Requests per duration band</caption>
                <thead>
                  <tr>
                    <th scope="col">Duration</th>
                    <th scope="col">Requests</th>
                  </tr>
                </thead>
                <tbody>
                  {[...counts].sort(([a], [b]) => a - b).map(([band, count]) => (
                    <tr key={band}>
                      <th scope="row">{bandLabel(detail.bands, band)}</th>
                      <td>{count.toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section aria-labelledby={`${id}-slow`}>
            <h2 id={`${id}-slow`}>Slowest traces</h2>
            {slowest.length === 0 ? (
              <p>No traces slower than the p95 in this range.</p>
            ) : (
              <ol>
                {slowest.map((t) => (
                  <li key={t.trace_id}>
                    <Link href={`/traces/${t.trace_id}`}>
                      {t.operation}, {ms(t.duration_ms)}
                      {t.errors ? ", with errors" : ""}
                    </Link>
                  </li>
                ))}
              </ol>
            )}
          </section>
        </>
      )}
    </main>
  );
}
