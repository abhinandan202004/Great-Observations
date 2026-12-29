"use client";

import { useEffect, useState } from "react";
import { getJson } from "@/lib/api";

export type ServiceFlag = {
  service: string;
  team: string;
  reason: "telemetry" | "change" | "runbook";
  last_seen: string | null; // null: never recorded
  flagged_at: string;
};

const WHAT = { telemetry: "telemetry", change: "change event", runbook: "approved runbook" };

/** "no change event for 41 days", or "no approved runbook on record". */
export function reason(flag: ServiceFlag, now = Date.now()): string {
  const what = `no ${WHAT[flag.reason]}`;
  if (flag.last_seen === null) return `${what} on record`;
  const hours = Math.max(1, Math.floor((now - Date.parse(flag.last_seen)) / 3_600_000));
  const [count, unit] = hours < 48 ? [hours, "hour"] : [Math.floor(hours / 24), "day"];
  return `${what} for ${count} ${unit}${count === 1 ? "" : "s"}`;
}

/** What has gone quiet, for one service or all of them; nothing at all when nothing has. */
export function ServiceFlags({ service }: { service?: string }) {
  const [flags, setFlags] = useState<ServiceFlag[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    getJson<ServiceFlag[]>("/service-flags")
      .then((found) => live && setFlags(found))
      .catch((reason) => live && setError(`Quiet services could not be checked. ${reason}`));
    return () => {
      live = false;
    };
  }, []);

  const byService = Map.groupBy(
    flags.filter((f) => !service || f.service === service),
    (f) => f.service,
  );
  if (error) return <p role="alert">{error}</p>;
  if (byService.size === 0) return null;
  const list = (
    <ul>
      {[...byService].map(([name, of]) => (
        <li key={name}>
          {!service && (
            <>
              <strong>{name}</strong> ({of[0].team}):{" "}
            </>
          )}
          {of.map((f) => reason(f)).join("; ")}
        </li>
      ))}
    </ul>
  );
  return (
    <section aria-labelledby="flags-heading">
      <h2 id="flags-heading">Needs attention</h2>
      {service ? (
        list
      ) : (
        <details>
          <summary>
            {byService.size} {byService.size === 1 ? "service has" : "services have"} gone quiet
          </summary>
          {list}
        </details>
      )}
    </section>
  );
}
