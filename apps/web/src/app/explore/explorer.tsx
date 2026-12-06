"use client";

import { useEffect, useState } from "react";
import { type Kind, SeriesChart } from "@/app/chart";
import { bounds, TimePicker, useSearch, useWindow } from "@/app/time-picker";
import { ValuesTable } from "@/app/values-table";
import { getJson } from "@/lib/api";
import {
  blank,
  MAX_PLOTTED,
  MAX_QUERIES,
  type Query,
  queryPath,
  readQueries,
  ready,
  type Series,
  seriesColor,
  seriesName,
  writeQuery,
} from "@/lib/explore";
import { QueryRow } from "./query-row";

const KINDS: [Kind, string][] = [
  ["line", "Line"],
  ["area", "Area"],
  ["bar", "Bar"],
];

export function Explorer() {
  const [params, update] = useSearch();
  const [window, tick] = useWindow(params);
  const [services, setServices] = useState<string[]>([]);
  const [results, setResults] = useState<(Series[] | string)[]>([]);
  const [hidden, setHidden] = useState<ReadonlySet<string>>(new Set());
  const [error, setError] = useState("");

  const kind = (KINDS.find(([value]) => value === params.get("kind"))?.[0] ??
    "line") as Kind;
  const read = readQueries(params);
  // An empty explorer starts with one blank query; it reaches the URL once it is edited.
  const queries = read.length ? read : [blank(services[0])];
  const setQueries = (next: Query[]) => update({ q: next.map(writeQuery) });

  useEffect(() => {
    getJson<string[]>("/services")
      .then(setServices)
      .catch((reason) => setError(String(reason)));
  }, []);

  const asked = JSON.stringify(queries);
  useEffect(() => {
    let live = true;
    const { from, to } = bounds(window);
    Promise.all(
      (JSON.parse(asked) as Query[]).map((query) =>
        ready(query)
          ? getJson<Series[]>(queryPath(query, from, to)).catch(
              (reason: Error) => reason.message,
            )
          : Promise.resolve([] as Series[]),
      ),
    ).then((found) => live && setResults(found));
    return () => {
      live = false;
    };
  }, [asked, window.from, window.to, tick]); // eslint-disable-line react-hooks/exhaustive-deps

  // Colours follow each series' place in the list, so hiding one never repaints the others.
  const listed = queries.flatMap((query, index) => {
    const found = results[index];
    return Array.isArray(found)
      ? found.map((series) => ({
          query,
          name: seriesName(query, series.labels),
          ...series,
        }))
      : [];
  });
  const shown = listed
    .map((series, index) => ({ ...series, color: seriesColor(index) }))
    .filter((series) => series.color && !hidden.has(series.name));
  const lines = shown.map(({ name, points, color, labels }) => ({
    name,
    points,
    color: color!,
    short: Object.values(labels).join(" ") || undefined,
  }));

  function toggle(name: string, on: boolean) {
    const next = new Set(hidden);
    if (on) next.delete(name);
    else next.add(name);
    setHidden(next);
  }

  return (
    <main className="shell wide" data-theme="ops">
      <h1>Explore</h1>
      {error && <p role="alert">{error}</p>}
      <TimePicker window={window} update={update} />

      <section aria-labelledby="queries-heading">
        <h2 id="queries-heading">Queries</h2>
        {queries.map((query, index) => (
          <QueryRow
            key={index}
            index={index}
            query={query}
            services={services}
            error={typeof results[index] === "string" ? results[index] : ""}
            onChange={(next) =>
              setQueries(queries.map((q, i) => (i === index ? next : q)))
            }
            onRemove={
              queries.length > 1
                ? () => setQueries(queries.filter((_, i) => i !== index))
                : undefined
            }
          />
        ))}
        <button
          type="button"
          disabled={queries.length >= MAX_QUERIES}
          onClick={() => setQueries([...queries, blank(services[0])])}
        >
          Add query
        </button>
      </section>

      <section aria-labelledby="chart-heading">
        <h2 id="chart-heading">Chart</h2>
        <div className="filters">
          <label>
            Chart type
            <select
              value={kind}
              onChange={(e) =>
                update({
                  kind: e.target.value === "line" ? null : e.target.value,
                })
              }
            >
              {KINDS.map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </label>
        </div>
        {lines.length ? (
          <>
            <SeriesChart
              label={`${KINDS.find(([v]) => v === kind)![1]} chart of ${lines
                .map((line) => line.name)
                .join(", ")}. The table below lists each series' values.`}
              lines={lines}
              kind={kind}
              onZoom={(from, to) =>
                update({ from: from.toISOString(), to: to.toISOString() })
              }
            />
            <p className="status">
              Drag across the chart to zoom into that range.
            </p>
          </>
        ) : (
          <p>
            {queries.some(ready)
              ? "No samples in this range. Try a longer one."
              : "Choose a metric to chart it."}
          </p>
        )}
        {listed.length > 0 && (
          <fieldset className="series-toggles">
            <legend>Series shown</legend>
            {listed.map((series, index) => {
              const color = seriesColor(index);
              return (
                <label key={index} className="check">
                  <input
                    type="checkbox"
                    checked={color !== null && !hidden.has(series.name)}
                    disabled={color === null}
                    onChange={(e) => toggle(series.name, e.target.checked)}
                  />
                  {color && (
                    <span
                      className="swatch"
                      style={
                        { "--swatch": `var(${color})` } as React.CSSProperties
                      }
                      aria-hidden="true"
                    />
                  )}
                  {series.name}
                  {color === null &&
                    ` (not drawn: the chart holds ${MAX_PLOTTED} series)`}
                </label>
              );
            })}
          </fieldset>
        )}
      </section>

      {listed.length > 0 && (
        <section>
          <ValuesTable caption="Values over the range" rows={listed} />
        </section>
      )}
    </main>
  );
}
