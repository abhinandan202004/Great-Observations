"use client";

import { useEffect, useState } from "react";
import { ServiceFlags } from "@/app/service-flags";
import { bounds, TimePicker, useSearch, useWindow } from "@/app/time-picker";
import { getJson } from "@/lib/api";
import type { Figures } from "@/lib/apm";
import { FiguresTable } from "./figures-table";

export function ServicesView() {
  const [params, update] = useSearch();
  const [window, tick] = useWindow(params);
  const [services, setServices] = useState<Figures[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    const { from, to } = bounds(window);
    getJson<Figures[]>(`/apm/services?${new URLSearchParams({ since: from, until: to })}`)
      .then((found) => {
        if (!live) return;
        setServices(found);
        setError("");
      })
      .catch((reason) => live && setError(String(reason)));
    return () => {
      live = false;
    };
  }, [window.from, window.to, tick]); // eslint-disable-line react-hooks/exhaustive-deps

  const range = params.toString();
  return (
    <main className="shell wide" data-theme="ops">
      <h1>Services</h1>
      <TimePicker window={window} update={update} />
      {error && <p role="alert">{error}</p>}
      {services?.length === 0 && <p>No service answered a traced request in this range.</p>}
      {services && services.length > 0 && (
        <FiguresTable
          caption="Requests each service answered, from its server spans"
          first="Service"
          rows={services}
          href={(name) => `/services/${encodeURIComponent(name)}${range ? `?${range}` : ""}`}
        />
      )}
      <ServiceFlags />
    </main>
  );
}
