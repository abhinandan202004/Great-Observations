"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { formatTime, getJson } from "@/lib/api";
import {
  HEALTH,
  type Health,
  type HostSummary,
  matches,
  reading,
  type SortKey,
  sortHosts,
} from "@/lib/hosts";
import { ServiceFlags } from "../service-flags";
import { HealthBadge, Sparkline } from "./parts";

const REFRESH_MS = 10_000;
const COLUMNS: [SortKey, string][] = [
  ["name", "Server"],
  ["status", "Health"],
  ["cpu_percent", "CPU"],
  ["memory_percent", "Memory"],
  ["disk_percent", "Disk"],
  ["load1", "Load"],
  ["uptime_seconds", "Uptime"],
  ["last_seen", "Last seen"],
];
const STATES = Object.keys(HEALTH) as Health[];

const hostPath = (name: string) =>
  `/infrastructure/${encodeURIComponent(name)}`;

export default function InfrastructurePage() {
  const [hosts, setHosts] = useState<HostSummary[] | null>(null);
  const [checked, setChecked] = useState("");
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("");
  const [health, setHealth] = useState<Health | "">("");
  // Worst first until someone picks a column.
  const [sort, setSort] = useState<{ key: SortKey; ascending: boolean }>({
    key: "status",
    ascending: false,
  });
  const [announcement, setAnnouncement] = useState("");

  useEffect(() => {
    let live = true;
    const load = () =>
      getJson<HostSummary[]>("/hosts")
        .then((found) => {
          if (!live) return;
          setHosts(found);
          setChecked(new Date().toISOString());
          setError("");
        })
        .catch((reason) => live && setError(String(reason)));
    load();
    const timer = setInterval(load, REFRESH_MS);
    return () => {
      live = false;
      clearInterval(timer);
    };
  }, []);

  const shown = sortHosts(
    (hosts ?? []).filter(
      (h) => (!health || h.status === health) && matches(h, filter),
    ),
    sort.key,
    sort.ascending,
  );

  function sortBy(key: SortKey, label: string) {
    const ascending = sort.key === key ? !sort.ascending : true;
    setSort({ key, ascending });
    setAnnouncement(
      `Sorted by ${label}, ${ascending ? "ascending" : "descending"}, ${shown.length} rows`,
    );
  }

  return (
    <main className="shell wide" data-theme="ops">
      <h1>Infrastructure</h1>
      <p className="status">
        {checked ? (
          <>
            Updated <time dateTime={checked}>{formatTime(checked)}</time>, every
            10 s.
          </>
        ) : (
          "Loading servers…"
        )}
      </p>
      {error && <p role="alert">{error}</p>}

      <section aria-label="Fleet health">
        <ul className="health-counts">
          {STATES.map((state) => (
            <li key={state}>
              <HealthBadge status={state} />{" "}
              <strong>
                {(hosts ?? []).filter((h) => h.status === state).length}
              </strong>
            </li>
          ))}
        </ul>
        <div className="filters" role="search">
          <label>
            Find a server
            <input
              type="search"
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              placeholder="Name, IP or OS"
            />
          </label>
          <label>
            Health
            <select
              value={health}
              onChange={(e) => setHealth(e.target.value as Health | "")}
            >
              <option value="">Any</option>
              {STATES.map((state) => (
                <option key={state} value={state}>
                  {HEALTH[state].label}
                </option>
              ))}
            </select>
          </label>
        </div>
      </section>

      <ServiceFlags />

      {hosts?.length === 0 && (
        <p>
          No server has reported in the last day. Start the agent on it, or
          point an OpenTelemetry Collector at <code>/v1/metrics</code>.
        </p>
      )}

      {shown.length > 0 && (
        <ul className="host-grid" aria-label="Servers">
          {shown.map((host) => (
            <li key={host.name}>
              <article className="host-tile" data-health={host.status}>
                <h2 className="host-name">
                  <Link className="card-link" href={hostPath(host.name)}>
                    {host.name}
                  </Link>
                </h2>
                <p>
                  <HealthBadge status={host.status} />
                  {host.reasons[0] && (
                    <span className="status"> {host.reasons[0]}</span>
                  )}
                </p>
                <dl className="readings">
                  {(
                    ["cpu_percent", "memory_percent", "disk_percent"] as const
                  ).map((metric) => (
                    <div key={metric}>
                      <dt>{COLUMNS.find(([key]) => key === metric)?.[1]}</dt>
                      <dd>{reading(metric, host.latest[metric])}</dd>
                    </div>
                  ))}
                </dl>
              </article>
            </li>
          ))}
        </ul>
      )}

      {hosts && hosts.length > 0 && (
        <section>
          <div
            className="table-wrapper"
            role="region"
            aria-labelledby="fleet-caption"
            tabIndex={0}
          >
            <table className="fleet">
              <caption id="fleet-caption">
                All servers: {shown.length} of {hosts.length} shown
              </caption>
              <thead>
                <tr>
                  {COLUMNS.map(([key, label]) => (
                    <th
                      key={key}
                      scope="col"
                      aria-sort={
                        sort.key === key
                          ? sort.ascending
                            ? "ascending"
                            : "descending"
                          : undefined
                      }
                    >
                      <button
                        type="button"
                        className="sort"
                        {...{ "aria-description": "Sortable" }}
                        onClick={() => sortBy(key, label)}
                      >
                        {label}
                        <span className="sort-icon" aria-hidden="true" />
                      </button>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {shown.map((host) => (
                  <tr key={host.name}>
                    <th scope="row">
                      <Link href={hostPath(host.name)}>{host.name}</Link>
                    </th>
                    <td>
                      <HealthBadge status={host.status} />
                    </td>
                    <td>
                      {reading("cpu_percent", host.latest.cpu_percent)}
                      <Sparkline
                        points={host.sparklines.cpu_percent}
                        ceiling={100}
                      />
                    </td>
                    <td>
                      {reading("memory_percent", host.latest.memory_percent)}
                      <Sparkline
                        points={host.sparklines.memory_percent}
                        ceiling={100}
                      />
                    </td>
                    <td>{reading("disk_percent", host.latest.disk_percent)}</td>
                    <td>{reading("load1", host.latest.load1)}</td>
                    <td>
                      {reading("uptime_seconds", host.latest.uptime_seconds)}
                    </td>
                    <td>
                      <time dateTime={host.last_seen}>
                        {formatTime(host.last_seen)}
                      </time>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
      <p role="status" className="visually-hidden">
        {announcement}
      </p>
    </main>
  );
}
