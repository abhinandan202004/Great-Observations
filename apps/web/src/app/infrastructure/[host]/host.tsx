"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { Chart } from "@/app/chart";
import { formatTime, getJson } from "@/lib/api";
import {
  bytes,
  GROUPS,
  type HostDetail,
  reading,
  type Series,
  seriesName,
} from "@/lib/hosts";
import { HealthBadge } from "../parts";

const REFRESH_MS = 15_000;
const RANGES: [number, string][] = [
  [15, "Last 15 minutes"],
  [60, "Last hour"],
  [360, "Last 6 hours"],
  [1440, "Last 24 hours"],
];

const latest = (series: Series) => series.points.at(-1)?.value;
const key = (series: Series) =>
  `${series.metric}|${JSON.stringify(series.attrs)}`;

export function Host() {
  const name = decodeURIComponent(useParams<{ host: string }>().host);
  const [minutes, setMinutes] = useState(60);
  const [detail, setDetail] = useState<HostDetail | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    const load = () => {
      const since = new Date(Date.now() - minutes * 60_000).toISOString();
      getJson<HostDetail>(
        `/hosts/${encodeURIComponent(name)}?since=${encodeURIComponent(since)}`,
      )
        .then((found) => {
          if (!live) return;
          setDetail(found);
          setError("");
        })
        .catch((reason) => live && setError(String(reason)));
    };
    load();
    const timer = setInterval(load, REFRESH_MS);
    return () => {
      live = false;
      clearInterval(timer);
    };
  }, [name, minutes]);

  const attrs = detail?.attrs ?? {};
  const inventory: [string, string | undefined][] = detail
    ? [
        ["Operating system", attrs["os.description"]?.toString()],
        ["Architecture", attrs["host.arch"]?.toString()],
        ["CPU cores", attrs["host.cpu.count"]?.toString()],
        [
          "Memory",
          attrs["host.memory.total_bytes"]
            ? bytes(Number(attrs["host.memory.total_bytes"]))
            : undefined,
        ],
        ["IP addresses", attrs["host.ip"]?.toString()],
        ["Agent", attrs["agent.version"]?.toString()],
        [
          "Uptime",
          detail.latest.uptime_seconds === undefined
            ? undefined
            : reading("uptime_seconds", detail.latest.uptime_seconds),
        ],
        ["First seen", formatTime(detail.first_seen)],
        ["Last seen", formatTime(detail.last_seen)],
      ]
    : [];

  return (
    <main className="shell wide" data-theme="ops">
      <p>
        <Link href="/infrastructure">All servers</Link>
      </p>
      <h1 className="host-name">{name}</h1>
      {error && <p role="alert">{error}</p>}
      {!detail && !error && <p className="status">Loading…</p>}

      {detail && (
        <>
          <section aria-labelledby="health-heading">
            <h2 id="health-heading">Health</h2>
            <p>
              <HealthBadge status={detail.status} />
            </p>
            {detail.reasons.length ? (
              <ul>
                {detail.reasons.map((reason) => (
                  <li key={reason}>{reason}</li>
                ))}
              </ul>
            ) : (
              <p>Every reading is within its limits.</p>
            )}
          </section>

          <section aria-labelledby="inventory-heading">
            <h2 id="inventory-heading">Inventory</h2>
            <dl className="inventory">
              {inventory
                .filter(([, value]) => value)
                .map(([label, value]) => (
                  <div key={label}>
                    <dt>{label}</dt>
                    <dd>{value}</dd>
                  </div>
                ))}
            </dl>
          </section>

          <section aria-labelledby="alerts-heading">
            <h2 id="alerts-heading">Open alerts</h2>
            {detail.alerts.length ? (
              <ul>
                {detail.alerts.map((alert) => (
                  <li key={alert.id}>
                    <strong>{alert.severity}</strong> {alert.rule}, on{" "}
                    {alert.metric}:{" "}
                    {alert.incident_id ? (
                      <Link href={`/incidents/${alert.incident_id}`}>
                        raised as an incident
                      </Link>
                    ) : (
                      <Link href="/drafts">a draft waiting to be raised</Link>
                    )}
                  </li>
                ))}
              </ul>
            ) : (
              <p>None open.</p>
            )}
          </section>

          <div className="filters">
            <label>
              Time range
              <select
                value={minutes}
                onChange={(e) => setMinutes(Number(e.target.value))}
              >
                {RANGES.map(([value, label]) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
            </label>
          </div>

          {GROUPS.map(([group, metrics]) => {
            const charted = detail.series
              .filter((s) => metrics.includes(s.metric))
              .sort(
                (a, b) => metrics.indexOf(a.metric) - metrics.indexOf(b.metric),
              );
            if (!charted.length) return null;
            return (
              <section key={group} aria-label={group}>
                <h2>{group}</h2>
                <div className="chart-grid">
                  {charted.map((series) => (
                    <figure key={key(series)}>
                      <figcaption>
                        {seriesName(series)}:{" "}
                        {reading(series.metric, latest(series))}
                      </figcaption>
                      <Chart
                        label={`${seriesName(series)}, latest ${reading(series.metric, latest(series))}`}
                        points={series.points}
                        changes={[]}
                      />
                    </figure>
                  ))}
                </div>
              </section>
            );
          })}

          {detail.logs && detail.logs.length > 0 && (
            <section>
              <div
                className="table-wrapper"
                role="region"
                aria-labelledby="logs-caption"
                tabIndex={0}
              >
                <table>
                  <caption id="logs-caption">Recent logs from {name}</caption>
                  <thead>
                    <tr>
                      <th scope="col">Time</th>
                      <th scope="col">Service</th>
                      <th scope="col">Level</th>
                      <th scope="col">Message</th>
                    </tr>
                  </thead>
                  <tbody>
                    {detail.logs.map((line) => (
                      <tr key={line.id ?? `${line.time}${line.message}`}>
                        <td>
                          <time dateTime={line.time}>
                            {formatTime(line.time)}
                          </time>
                        </td>
                        <td>{line.service}</td>
                        <td>{line.level}</td>
                        <td>{line.message}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}
        </>
      )}
    </main>
  );
}
