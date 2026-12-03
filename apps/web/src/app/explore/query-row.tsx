"use client";

import { useEffect, useState } from "react";
import { getJson } from "@/lib/api";
import { AGGS, type Agg, type Query } from "@/lib/explore";

const DAY_MS = 86_400_000;
/** The options, plus the current value when it is not among them yet (a link loads first). */
const withCurrent = (options: string[], current: string) =>
  current && !options.includes(current) ? [current, ...options] : options;

/** One query: which metric, how to aggregate it, and which of its series. */
export function QueryRow(props: {
  index: number;
  query: Query;
  services: string[];
  error: string;
  onChange: (query: Query) => void;
  onRemove?: () => void;
  /** Dashboards: the service a variable such as $service stands for, to list its options. */
  source?: string;
  /** Dashboards: filters offered beyond the label values, such as "host.name=$host". */
  extraFilters?: string[];
}) {
  const { index, query, services, error, onChange, onRemove } = props;
  const source = props.source ?? query.service;
  const [metrics, setMetrics] = useState<string[]>([]);
  const [labels, setLabels] = useState<Record<string, string[]>>({});
  const set = (change: Partial<Query>) => onChange({ ...query, ...change });

  useEffect(() => {
    if (!source) return;
    let live = true;
    const since = new Date(Date.now() - DAY_MS).toISOString();
    getJson<string[]>(
      `/services/${encodeURIComponent(source)}/metrics?since=${encodeURIComponent(since)}`,
    )
      .then((names) => live && setMetrics(names))
      .catch(() => live && setMetrics([]));
    return () => {
      live = false;
    };
  }, [source]);

  useEffect(() => {
    if (!source || !query.metric) return;
    let live = true;
    const params = new URLSearchParams({
      service: source,
      metric: query.metric,
    });
    getJson<Record<string, string[]>>(`/query/labels?${params}`)
      .then((found) => live && setLabels(found))
      .catch(() => live && setLabels({}));
    return () => {
      live = false;
    };
  }, [source, query.metric]);

  const keys = Object.keys(labels);
  const filters = [
    ...(props.extraFilters ?? []),
    ...keys.flatMap((key) => labels[key].map((value) => `${key}=${value}`)),
  ];

  return (
    <fieldset className="query-row">
      <legend>Query {index + 1}</legend>
      <div className="filters">
        <label>
          Service
          <select
            value={query.service}
            onChange={(e) =>
              set({
                service: e.target.value,
                metric: "",
                groupBy: "",
                filter: "",
              })
            }
          >
            {withCurrent(services, query.service).map((name) => (
              <option key={name}>{name}</option>
            ))}
          </select>
        </label>
        <label>
          Metric
          <select
            value={query.metric}
            onChange={(e) =>
              set({ metric: e.target.value, groupBy: "", filter: "" })
            }
          >
            <option value="">Choose a metric</option>
            {withCurrent(metrics, query.metric).map((name) => (
              <option key={name}>{name}</option>
            ))}
          </select>
        </label>
        <label>
          Aggregate
          <select
            value={query.agg}
            onChange={(e) => set({ agg: e.target.value as Agg })}
          >
            {AGGS.map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Group by
          <select
            value={query.groupBy}
            onChange={(e) => set({ groupBy: e.target.value })}
          >
            <option value="">Nothing: one series</option>
            {withCurrent(keys, query.groupBy).map((key) => (
              <option key={key}>{key}</option>
            ))}
          </select>
        </label>
        <label>
          Only
          <select
            value={query.filter}
            onChange={(e) => set({ filter: e.target.value })}
          >
            <option value="">Every series</option>
            {withCurrent(filters, query.filter).map((pair) => (
              <option key={pair} value={pair}>
                {pair.replace("=", " is ")}
              </option>
            ))}
          </select>
        </label>
        <label className="check">
          <input
            type="checkbox"
            checked={query.rate}
            onChange={(e) => set({ rate: e.target.checked })}
          />
          Per-second rate, for counters
        </label>
        {onRemove && (
          <button
            type="button"
            onClick={onRemove}
            aria-label={`Remove query ${index + 1}`}
          >
            Remove
          </button>
        )}
      </div>
      {error && <p role="alert">{error}</p>}
    </fieldset>
  );
}
