"use client";

import Link from "next/link";
import { useEffect, useId, useState } from "react";
import { ServiceGraph } from "@/app/apm-charts";
import { bounds, TimePicker, useSearch, useWindow } from "@/app/time-picker";
import { getJson } from "@/lib/api";
import { errorState, perSecond, type ServiceMap } from "@/lib/apm";

export function ServiceMapView() {
  const id = useId();
  const [params, update] = useSearch();
  const [window, tick] = useWindow(params);
  const [map, setMap] = useState<ServiceMap | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    const { from, to } = bounds(window);
    getJson<ServiceMap>(`/apm/map?${new URLSearchParams({ since: from, until: to })}`)
      .then((found) => {
        if (!live) return;
        setMap(found);
        setError("");
      })
      .catch((reason) => live && setError(String(reason)));
    return () => {
      live = false;
    };
  }, [window.from, window.to, tick]); // eslint-disable-line react-hooks/exhaustive-deps

  const services = new Set(map?.nodes.filter((n) => n.kind === "service").map((n) => n.name));
  const name = (node: string) =>
    services.has(node) ? <Link href={`/services/${encodeURIComponent(node)}`}>{node}</Link> : node;

  return (
    <main className="shell wide" data-theme="ops">
      <h1>Service map</h1>
      <TimePicker window={window} update={update} />
      {error && <p role="alert">{error}</p>}
      {map?.nodes.length === 0 && <p>No traced calls in this range.</p>}
      {map && map.nodes.length > 0 && (
        <>
          <ServiceGraph
            label={`Map of ${map.nodes.length} services and databases and the ${map.edges.length} calls between them; the table below lists every call.`}
            map={map}
          />
          <div className="table-wrapper" role="region" aria-labelledby={id} tabIndex={0}>
            <table>
              <caption id={id}>Calls between services and databases</caption>
              <thead>
                <tr>
                  <th scope="col">From</th>
                  <th scope="col">To</th>
                  <th scope="col">Calls</th>
                  <th scope="col">Errors</th>
                </tr>
              </thead>
              <tbody>
                {map.edges.map((edge) => {
                  const state = errorState(edge.error_percent);
                  return (
                    <tr key={`${edge.source}>${edge.target}`}>
                      <th scope="row">{name(edge.source)}</th>
                      <td>{name(edge.target)}</td>
                      <td>{perSecond(edge.rate)}</td>
                      <td
                        data-level={
                          state.word === "failing" ? "error" : state.word === "degraded" ? "warning" : undefined
                        }
                      >
                        {edge.error_percent}%, {state.word}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </>
      )}
    </main>
  );
}
