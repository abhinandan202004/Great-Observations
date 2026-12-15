"use client";

import Link from "next/link";
import { match, useSimilar } from "@/lib/similar";

const SAYS = {
  loading: "Finding similar incidents…",
  waiting: "Finding similar incidents…",
  late: "Not ready yet; reload the page in a moment.",
  failed: "Similar incidents could not be loaded.",
} as const;

/** Resolved and closed incidents most like this one, closest first. */
export function SimilarIncidents({ incidentId, version }: { incidentId: string; version: number }) {
  const { state, incidents } = useSimilar(incidentId, version);
  return (
    <>
      <h2>Similar past incidents</h2>
      {state !== "ready" ? (
        <p className="status">{SAYS[state]}</p>
      ) : incidents.length === 0 ? (
        <p className="status">No similar past incidents yet.</p>
      ) : (
        <ol>
          {incidents.map((incident) => (
            <li key={incident.id}>
              <Link href={`/incidents/${incident.id}`}>
                #{incident.number} {incident.title}
              </Link>{" "}
              <span className="status">
                {match(incident)}, {incident.status}
              </span>
            </li>
          ))}
        </ol>
      )}
    </>
  );
}
