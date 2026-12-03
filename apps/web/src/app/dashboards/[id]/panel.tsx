"use client";

import { useEffect, useState } from "react";
import { SeriesChart } from "@/app/chart";
import { bounds } from "@/app/time-picker";
import { type Listed, ValuesTable } from "@/app/values-table";
import { getJson } from "@/lib/api";
import type { Panel } from "@/lib/dashboards";
import {
  formatValue,
  MAX_PLOTTED,
  type Query,
  queryPath,
  type Series,
  seriesColor,
  seriesName,
} from "@/lib/explore";
import type { Window } from "@/lib/timerange";

const CHARTS = { line: "Line", area: "Area", bar: "Bar" } as const;
type Row = Listed & { short: string }; // short: the series' own labels, for its line-end label

/** One panel: its queries over the window, drawn as its kind. A failure stays inside it. */
export function PanelView(props: {
  panel: Panel;
  window: Window;
  tick: number;
  onZoom: (from: Date, to: Date) => void;
}) {
  const { panel, window, tick, onZoom } = props;
  const [found, setFound] = useState<(Series[] | string)[] | null>(null);

  const asked = JSON.stringify(panel.queries);
  useEffect(() => {
    let live = true;
    const { from, to } = bounds(window);
    Promise.all(
      (JSON.parse(asked) as Query[]).map((query) =>
        getJson<Series[]>(queryPath(query, from, to)).catch((reason: Error) => reason.message),
      ),
    ).then((answers) => live && setFound(answers));
    return () => {
      live = false;
    };
  }, [asked, window.from, window.to, tick]); // eslint-disable-line react-hooks/exhaustive-deps

  const listed: Row[] = panel.queries.flatMap((query, index) => {
    const answer = found?.[index];
    return Array.isArray(answer)
      ? answer.map((series) => ({
          query,
          name: seriesName(query, series.labels),
          short: Object.values(series.labels).join(" "),
          points: series.points,
        }))
      : [];
  });
  const failed = found?.find((answer): answer is string => typeof answer === "string");
  const shown = listed.slice(0, MAX_PLOTTED);
  const latest = (series: Listed) => series.points.at(-1)?.value;

  function content() {
    if (found === null) return <p className="status">Loading…</p>;
    if (failed) return <p role="alert">{failed}</p>;
    if (!listed.length) return <p className="status">No samples in this range.</p>;
    switch (panel.kind) {
      case "line":
      case "area":
      case "bar":
        return (
          <SeriesChart
            label={`${CHARTS[panel.kind]} chart of ${shown.map((s) => s.name).join(", ")}.`}
            kind={panel.kind}
            lines={shown.map((series, index) => ({
              name: series.name,
              points: series.points,
              color: seriesColor(index)!,
              short: series.short || undefined,
            }))}
            onZoom={onZoom}
          />
        );
      case "stat":
        return (
          <ul className="stats">
            {shown.map((series) => (
              <li key={series.name}>
                <strong>{formatValue(series.query, latest(series))}</strong>
                {listed.length > 1 && <span>{series.name}</span>}
              </li>
            ))}
          </ul>
        );
      case "gauge":
        return (
          <ul className="gauges">
            {shown.map((series) => (
              <li key={series.name}>
                <strong>{formatValue(series.query, latest(series))}</strong>
                <meter
                  min={0}
                  max={panel.max ?? 100}
                  value={latest(series) ?? 0}
                  aria-label={`${series.name}, of ${panel.max ?? 100}`}
                />
                {listed.length > 1 && <span>{series.name}</span>}
              </li>
            ))}
          </ul>
        );
      case "table":
        return <ValuesTable caption={`${panel.title}, over the range`} rows={listed} />;
    }
  }

  return (
    <article className="panel">
      <h2>{panel.title}</h2>
      {content()}
      {listed.length > MAX_PLOTTED && panel.kind !== "table" && (
        <p className="status">
          Showing {MAX_PLOTTED} of {listed.length} series.
        </p>
      )}
    </article>
  );
}
