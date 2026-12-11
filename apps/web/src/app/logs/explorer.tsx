"use client";

import { type FormEvent, useEffect, useId, useRef, useState } from "react";
import { SeriesChart } from "@/app/chart";
import { bounds, TimePicker, useSearch, useWindow } from "@/app/time-picker";
import { getJson } from "@/lib/api";
import type { Series } from "@/lib/explore";
import {
  appendOlder,
  cursor,
  type Facets,
  FILTERS,
  type Filter,
  filterQuery,
  LEVEL_COLOR,
  type LogLine,
  mergeTail,
  PAGE,
  TAIL_MS,
  toggleFilter,
} from "@/lib/logs";
import { resolve } from "@/lib/timerange";
import { FacetList } from "./facets";
import { LogRow } from "./log-row";

const FILTER_NAMES: Record<Filter, string> = { service: "Service", level: "Level", match: "" };

export function LogsExplorer() {
  const id = useId();
  const [params, update] = useSearch();
  const [window, tick] = useWindow(params);
  const [lines, setLines] = useState<LogLine[] | null>(null);
  const [more, setMore] = useState(false);
  const [volume, setVolume] = useState<Series[]>([]);
  const [facets, setFacets] = useState<Facets | null>(null);
  const [error, setError] = useState("");
  const [arrived, setArrived] = useState(0);
  const shown = useRef<LogLine[]>([]);
  useEffect(() => {
    shown.current = lines ?? []; // the tail and Load older read the lines without re-subscribing
  }, [lines]);

  const tail = params.get("tail") === "1";
  const asked = filterQuery(params, window.from, window.to).toString();

  useEffect(() => {
    let live = true;
    const { from, to } = bounds(window);
    const range = filterQuery(new URLSearchParams(asked), from, to);
    Promise.all([
      getJson<LogLine[]>(`/logs?${range}&limit=${PAGE}`),
      getJson<Series[]>(`/logs/histogram?${range}`),
      getJson<Facets>(`/logs/facets?${range}`),
    ])
      .then(([found, bars, counts]) => {
        if (!live) return;
        setLines(found);
        setMore(found.length === PAGE);
        setVolume(bars);
        setFacets(counts);
        setError("");
        setArrived(0);
      })
      .catch((reason) => live && setError(String(reason)));
    return () => {
      live = false;
    };
    // `asked` already holds the window's from and to; tick re-reads a relative window.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [asked, tick]);

  useEffect(() => {
    if (!tail) return;
    const timer = setInterval(async () => {
      if (document.visibilityState !== "visible") return; // no polling a hidden tab
      const newest = shown.current[0];
      const search = new URLSearchParams(asked); // its since is the window's start, unresolved
      const query = filterQuery(search, resolve(search.get("since")!, Date.now())!.toISOString());
      if (newest) query.set("after", cursor(newest));
      try {
        const newer = await getJson<LogLine[]>(`/logs?${query}&limit=${PAGE}`);
        if (!newer.length) return;
        setLines((now) => mergeTail(now ?? [], newer));
        setArrived((n) => n + newer.length);
      } catch (reason) {
        setError(String(reason));
      }
    }, TAIL_MS);
    return () => clearInterval(timer);
  }, [tail, asked]);

  async function older() {
    const last = shown.current.at(-1);
    if (!last) return;
    const { from, to } = bounds(window);
    const query = filterQuery(params, from, to);
    query.set("before", cursor(last));
    try {
      const page = await getJson<LogLine[]>(`/logs?${query}&limit=${PAGE}`);
      setLines((now) => appendOlder(now ?? [], page));
      setMore(page.length === PAGE);
    } catch (reason) {
      setError(String(reason));
    }
  }

  function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = String(new FormData(event.currentTarget).get("q") ?? "").trim();
    update({ q: text || null });
  }

  const active = (filter: Filter, value: string) => params.getAll(filter).includes(value);
  const toggle = (filter: Filter, value: string) =>
    update({ [filter]: toggleFilter(filter, params.getAll(filter), value) });
  const chosen = FILTERS.flatMap((filter) =>
    params.getAll(filter).map((value) => [filter, value] as const),
  );

  return (
    <main className="shell wide" data-theme="ops">
      <h1>Logs</h1>
      <div className="explore-bar">
        <TimePicker window={window} update={update} />
        <form className="filters" role="search" onSubmit={search} key={params.get("q") ?? ""}>
          <label>
            Text, correlation ID or trace ID
            <input type="search" name="q" maxLength={200} defaultValue={params.get("q") ?? ""} />
          </label>
          <button type="submit">Search</button>
        </form>
        <button
          type="button"
          aria-pressed={tail}
          onClick={() => update({ tail: tail ? null : "1" })}
        >
          {tail ? "Pause live tail" : "Live tail"}
        </button>
      </div>
      <p role="status" className="status">
        {tail && `Live: ${arrived.toLocaleString()} new lines since the last search.`}
      </p>
      {chosen.length > 0 && (
        <ul className="chosen" aria-label="Filters in use">
          {chosen.map(([filter, value]) => (
            <li key={`${filter}:${value}`}>
              <button type="button" onClick={() => toggle(filter, value)}>
                Remove {FILTER_NAMES[filter] ? `${FILTER_NAMES[filter]}: ` : ""}
                {value}
              </button>
            </li>
          ))}
        </ul>
      )}
      {error && <p role="alert">{error}</p>}

      <section aria-labelledby={`${id}-volume`}>
        <h2 id={`${id}-volume`}>Volume</h2>
        <SeriesChart
          label="Bar chart of matching lines per time bucket, one bar per level. Drag across it to narrow the time range; each level's count is under Filter by."
          kind="bar"
          lines={volume.map((series) => ({
            name: series.labels.level,
            points: series.points,
            color: LEVEL_COLOR[series.labels.level] ?? "--series-1",
          }))}
          onZoom={(from, to) => update({ from: from.toISOString(), to: to.toISOString() })}
        />
      </section>

      <div className="logs-layout">
        {facets && <FacetList facets={facets} active={active} toggle={toggle} />}
        <section aria-labelledby={`${id}-lines`}>
          <h2 id={`${id}-lines`}>Lines</h2>
          {lines?.length === 0 && <p>No log lines match.</p>}
          {lines && lines.length > 0 && (
            <div
              className="table-wrapper"
              role="region"
              aria-labelledby={`${id}-lines`}
              tabIndex={0}
            >
              <table className="log-table">
                <thead>
                  <tr>
                    <th scope="col">Time</th>
                    <th scope="col">Level</th>
                    <th scope="col">Service</th>
                    <th scope="col">Message</th>
                  </tr>
                </thead>
                <tbody>
                  {lines.map((line) => (
                    <LogRow key={line.id} line={line} onTrace={(trace) => update({ q: trace })} />
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {more && (
            <button type="button" onClick={older}>
              Load older
            </button>
          )}
        </section>
      </div>
    </main>
  );
}
