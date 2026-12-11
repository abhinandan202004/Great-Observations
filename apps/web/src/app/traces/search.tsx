"use client";

import Link from "next/link";
import { type FormEvent, useEffect, useId, useState } from "react";
import { SortableHead } from "@/app/sortable-head";
import { bounds, TimePicker, useSearch, useWindow } from "@/app/time-picker";
import { getJson } from "@/lib/api";
import { next, type Sort, sortRows } from "@/lib/sort";
import { ms, type TraceSummary } from "@/lib/traces";

const COLUMNS: [keyof TraceSummary, string][] = [
  ["operation", "Operation"],
  ["service", "Service"],
  ["start", "Started"],
  ["duration_ms", "Duration"],
  ["spans", "Spans"],
  ["errors", "Errors"],
];
const SEARCHED = ["service", "operation", "min_ms", "errors"] as const;

export function TraceSearch() {
  const id = useId();
  const [params, update] = useSearch();
  const [window, tick] = useWindow(params);
  const [services, setServices] = useState<string[]>([]);
  const [traces, setTraces] = useState<TraceSummary[] | null>(null);
  const [sort, setSort] = useState<Sort>({ key: "start", ascending: false });
  const [announcement, setAnnouncement] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    getJson<string[]>("/services")
      .then(setServices)
      .catch(() => setServices([]));
  }, []);

  const asked = new URLSearchParams(
    SEARCHED.flatMap((key) => (params.get(key) ? [[key, params.get(key)!]] : [])),
  ).toString();
  useEffect(() => {
    let live = true;
    const { from, to } = bounds(window);
    const query = new URLSearchParams(asked);
    query.set("since", from);
    query.set("until", to);
    if (query.get("errors")) query.set("errors", "true");
    getJson<TraceSummary[]>(`/traces?${query}`)
      .then((found) => {
        if (!live) return;
        setTraces(found);
        setError("");
      })
      .catch((reason) => live && setError(String(reason)));
    return () => {
      live = false;
    };
  }, [asked, window.from, window.to, tick]); // eslint-disable-line react-hooks/exhaustive-deps

  function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    update(
      Object.fromEntries(
        SEARCHED.map((key) => [key, String(form.get(key) ?? "").trim() || null]),
      ),
    );
  }

  const value = (key: string) => (t: TraceSummary) => {
    const v = t[key as keyof TraceSummary];
    return key === "start" ? Date.parse(String(v)) : typeof v === "boolean" ? Number(v) : (v as string | number);
  };
  const shown = traces ? sortRows(traces, value(sort.key), sort.ascending) : [];

  return (
    <main className="shell wide" data-theme="ops">
      <h1>Traces</h1>
      <div className="explore-bar">
        <TimePicker window={window} update={update} />
        {/* Rebuilt when the services arrive, so the chosen one is selected. */}
        <form
          className="filters"
          role="search"
          onSubmit={search}
          key={`${asked}|${services.length}`}
        >
          <label>
            Service
            <select name="service" defaultValue={params.get("service") ?? ""}>
              <option value="">All</option>
              {services.map((name) => (
                <option key={name}>{name}</option>
              ))}
            </select>
          </label>
          <label>
            Operation
            <input name="operation" maxLength={200} defaultValue={params.get("operation") ?? ""} />
          </label>
          <label>
            Slower than (ms)
            <input
              name="min_ms"
              type="number"
              min={0}
              step="any"
              inputMode="decimal"
              defaultValue={params.get("min_ms") ?? ""}
            />
          </label>
          <label className="check">
            <input
              type="checkbox"
              name="errors"
              value="1"
              defaultChecked={params.get("errors") === "1"}
            />{" "}
            Errors only
          </label>
          <button type="submit">Search</button>
        </form>
      </div>
      {error && <p role="alert">{error}</p>}
      <p role="status" className="status">
        {announcement}
      </p>
      {traces?.length === 0 && <p>No traces match.</p>}
      {shown.length > 0 && (
        <div className="table-wrapper" role="region" aria-labelledby={`${id}-caption`} tabIndex={0}>
          <table>
            <caption id={`${id}-caption`}>
              Newest {shown.length} matching traces
            </caption>
            <SortableHead
              columns={COLUMNS}
              sort={sort}
              onSort={(key, label) => {
                const sorted = next(sort, key);
                setSort(sorted);
                setAnnouncement(
                  `Sorted by ${label}, ${sorted.ascending ? "ascending" : "descending"}.`,
                );
              }}
            />
            <tbody>
              {shown.map((t) => (
                <tr key={t.trace_id}>
                  <th scope="row">
                    <Link href={`/traces/${t.trace_id}`}>{t.operation}</Link>
                  </th>
                  <td>{t.services.length > 1 ? `${t.service} (+${t.services.length - 1})` : t.service}</td>
                  <td>
                    <time dateTime={t.start}>{new Date(t.start).toLocaleString()}</time>
                  </td>
                  <td>{ms(t.duration_ms)}</td>
                  <td>{t.spans}</td>
                  <td data-level={t.errors ? "error" : undefined}>{t.errors ? "Error" : "None"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </main>
  );
}
