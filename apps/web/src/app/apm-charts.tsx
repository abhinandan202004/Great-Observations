"use client";

import { GraphChart, HeatmapChart } from "echarts/charts";
import { GridComponent, TooltipComponent, VisualMapComponent } from "echarts/components";
import * as echarts from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import { useEffect, useRef } from "react";
import { bandLabel, type Cell, errorState, type ServiceMap } from "@/lib/apm";

echarts.use([
  GraphChart,
  HeatmapChart,
  GridComponent,
  TooltipComponent,
  VisualMapComponent,
  CanvasRenderer,
]);

/** An echarts canvas whose option is rebuilt from the page's theme tokens on every change.
 * The canvas is opaque to screen readers: each caller also lists the same figures in a table. */
function Canvas(props: {
  label: string;
  className: string;
  option: (token: (name: string) => string) => echarts.EChartsCoreOption;
}) {
  const element = useRef<HTMLDivElement>(null);
  const chart = useRef<echarts.ECharts>(null);
  useEffect(() => {
    const created = echarts.init(element.current);
    chart.current = created;
    const resize = () => created.resize();
    window.addEventListener("resize", resize);
    return () => {
      window.removeEventListener("resize", resize);
      created.dispose();
    };
  }, []);
  const { option } = props;
  useEffect(() => {
    if (!element.current || !chart.current) return;
    const style = getComputedStyle(element.current);
    chart.current.setOption(option((name) => style.getPropertyValue(name).trim()), true);
  }, [option]);
  return <div ref={element} role="img" aria-label={props.label} className={props.className} />;
}

/** Requests per time step and duration band, darker for more (one sequential hue). */
export function LatencyHeatmap(props: { label: string; cells: Cell[]; bands: number[] }) {
  const { cells, bands } = props;
  const times = [...new Set(cells.map((c) => c.time))].sort();
  const rows = Array.from({ length: bands.length + 1 }, (_, band) => bandLabel(bands, band));
  const most = Math.max(1, ...cells.map((c) => c.count));
  return (
    <Canvas
      label={props.label}
      className="chart"
      option={(token) => ({
        animation: false,
        grid: { left: 112, right: 24, top: 12, bottom: 56 },
        tooltip: {
          backgroundColor: token("--color-paper-2"),
          borderColor: token("--color-rule"),
          textStyle: { color: token("--color-ink") },
        },
        xAxis: {
          type: "category",
          data: times.map((t) => new Date(t).toLocaleTimeString()),
          axisLabel: { color: token("--color-muted") },
          axisLine: { lineStyle: { color: token("--color-rule") } },
        },
        yAxis: {
          type: "category",
          data: rows,
          axisLabel: { color: token("--color-muted") },
          axisLine: { lineStyle: { color: token("--color-rule") } },
        },
        visualMap: {
          min: 0,
          max: most,
          calculable: false,
          orient: "horizontal",
          left: "center",
          bottom: 0,
          textStyle: { color: token("--color-muted") },
          inRange: { color: [token("--color-paper-2"), token("--color-accent")] },
        },
        series: [
          {
            type: "heatmap",
            name: "Requests",
            data: cells.map((c) => [times.indexOf(c.time), c.band, c.count]),
          },
        ],
      })}
    />
  );
}

/** Services and databases as nodes, calls as arrows; each node's label carries its error rate,
 * so its colour is never the only sign. */
export function ServiceGraph(props: { label: string; map: ServiceMap }) {
  const { map } = props;
  return (
    <Canvas
      label={props.label}
      className="chart service-map"
      option={(token) => ({
        animation: false,
        tooltip: {
          backgroundColor: token("--color-paper-2"),
          borderColor: token("--color-rule"),
          textStyle: { color: token("--color-ink") },
        },
        series: [
          {
            type: "graph",
            layout: "force",
            force: { repulsion: 600, edgeLength: 160 },
            roam: "move", // drag to pan; the wheel keeps scrolling the page
            edgeSymbol: ["none", "arrow"],
            edgeSymbolSize: 10,
            label: { show: true, position: "bottom", color: token("--color-ink") },
            lineStyle: { color: token("--color-muted"), width: 2, curveness: 0.1 },
            data: map.nodes.map((node) => ({
              name: node.name,
              symbol: node.kind === "database" ? "roundRect" : "circle",
              symbolSize: 36,
              itemStyle: {
                color: token(errorState(node.error_percent).token),
                borderColor: token("--color-paper"),
                borderWidth: 2,
              },
              label: { formatter: `${node.name}\n${node.error_percent}% errors` },
            })),
            links: map.edges.map((edge) => ({ source: edge.source, target: edge.target })),
          },
        ],
      })}
    />
  );
}
