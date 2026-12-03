"use client";

import { BarChart, LineChart } from "echarts/charts";
import {
  DataZoomComponent,
  GridComponent,
  MarkLineComponent,
  ToolboxComponent,
  TooltipComponent,
} from "echarts/components";
import * as echarts from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import { useEffect, useRef } from "react";

echarts.use([
  LineChart,
  BarChart,
  GridComponent,
  MarkLineComponent,
  TooltipComponent,
  ToolboxComponent,
  DataZoomComponent,
  CanvasRenderer,
]);

export type Point = { time: string; value: number };
export type Change = { time: string; kind: string; summary: string };
export type Kind = "line" | "area" | "bar";
/** One series; ``color`` is a token name such as ``--series-1``, resolved from the page. */
export type Plotted = {
  name: string;
  points: Point[];
  color: string;
  /** What tells this series apart (say, its host), for the label at the line's end. */
  short?: string;
};
type Inks = { ink: string; muted: string; rule: string; paper: string };

/** Series as lines, areas or bars on one axis, with each change event as a labelled marker.
 * Two to four series also carry their name at the line's end (dataviz: direct labels). */
export function chartOption(
  lines: (Plotted & { resolved: string })[],
  changes: Change[],
  inks: Inks,
  kind: Kind = "line",
) {
  const direct = kind !== "bar" && lines.length > 1 && lines.length <= 4;
  return {
    animation: false,
    grid: { left: 64, right: direct ? 120 : 24, top: 28, bottom: 28 },
    tooltip: {
      trigger: "axis",
      backgroundColor: inks.paper,
      borderColor: inks.rule,
      textStyle: { color: inks.ink },
    },
    // Invisible: it only provides the drag-to-select zoom, which the chart switches on itself.
    toolbox: {
      itemSize: 0,
      feature: { dataZoom: { yAxisIndex: "none", iconStyle: { opacity: 0 } } },
    },
    xAxis: {
      type: "time",
      axisLabel: { color: inks.muted },
      axisLine: { lineStyle: { color: inks.rule } },
    },
    yAxis: {
      type: "value",
      axisLabel: { color: inks.muted },
      splitLine: { lineStyle: { color: inks.rule, opacity: 0.5 } },
    },
    series: lines.map((line, index) => ({
      name: line.name,
      type: kind === "bar" ? "bar" : "line",
      showSymbol: false,
      lineStyle: { width: 2, color: line.resolved },
      itemStyle: {
        color: line.resolved,
        borderRadius: kind === "bar" ? [4, 4, 0, 0] : 0,
      },
      ...(kind === "area" ? { areaStyle: { opacity: 0.18 } } : {}),
      ...(direct
        ? {
            endLabel: {
              show: true,
              formatter: () => line.short ?? line.name,
              color: inks.ink,
            },
            // Series that meet at the end would print their names on top of each other.
            labelLayout: { moveOverlap: "shiftY" },
          }
        : {}),
      data: line.points.map((point) => [point.time, point.value]),
      markLine: {
        symbol: "none",
        lineStyle: { color: inks.muted, type: "dashed" },
        label: { formatter: "{b}", color: inks.muted },
        data:
          index === 0
            ? changes.map((change) => ({
                name: change.kind,
                xAxis: change.time,
              }))
            : [],
      },
    })),
  };
}

export function SeriesChart(props: {
  label: string;
  lines: Plotted[];
  changes?: Change[];
  kind?: Kind;
  /** Dragging across the chart picks this range; without it the chart does not zoom. */
  onZoom?: (from: Date, to: Date) => void;
}) {
  const element = useRef<HTMLDivElement>(null);
  const chart = useRef<echarts.ECharts>(null);
  const onZoom = useRef(props.onZoom);
  useEffect(() => {
    onZoom.current = props.onZoom;
  }, [props.onZoom]);

  useEffect(() => {
    const created = echarts.init(element.current);
    chart.current = created;
    const resize = () => created.resize();
    window.addEventListener("resize", resize);
    // A drag reports the values it covers; a reset (below) reports only percentages.
    type Range = { startValue?: number; endValue?: number };
    created.on("datazoom", (event) => {
      const zoom = ((event as { batch?: Range[] }).batch?.[0] ??
        event) as Range;
      if (zoom.startValue !== undefined && zoom.endValue !== undefined) {
        onZoom.current?.(new Date(zoom.startValue), new Date(zoom.endValue));
      }
    });
    return () => {
      window.removeEventListener("resize", resize);
      created.dispose();
    };
  }, []);

  const { lines, changes = [], kind = "line" } = props;
  const zoomable = props.onZoom !== undefined;
  useEffect(() => {
    if (!element.current || !chart.current) return;
    // The page's theme tokens, so the chart follows the theme.
    const style = getComputedStyle(element.current);
    const token = (name: string) => style.getPropertyValue(name).trim();
    chart.current.setOption(
      chartOption(
        lines.map((line) => ({ ...line, resolved: token(line.color) })),
        changes,
        {
          ink: token("--color-ink"),
          muted: token("--color-muted"),
          rule: token("--color-rule"),
          paper: token("--color-paper-2"),
        },
        kind,
      ),
      // Only the series are replaced: rebuilding the zoom tool would replay the last drag.
      { replaceMerge: ["series"] },
    );
    if (zoomable) {
      // New data covers the window the page asked for, so show all of it.
      chart.current.dispatchAction({ type: "dataZoom", start: 0, end: 100 });
      chart.current.dispatchAction({
        type: "takeGlobalCursor",
        key: "dataZoomSelect",
        dataZoomSelectActive: true,
      });
    }
  }, [lines, changes, kind, zoomable]);

  // The canvas is opaque to screen readers: the label names what it shows, and every page
  // that draws one also lists its values in text.
  return (
    <div ref={element} role="img" aria-label={props.label} className="chart" />
  );
}

/** One metric in the accent colour, with its change markers. */
export function Chart(props: {
  label: string;
  points: Point[];
  changes: Change[];
}) {
  const { label, points, changes } = props;
  return (
    <SeriesChart
      label={label}
      lines={[{ name: label, points, color: "--color-accent" }]}
      changes={changes}
    />
  );
}
