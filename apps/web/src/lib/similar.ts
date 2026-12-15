"use client";

import { useEffect, useState } from "react";
import { getJson } from "./api";
import type { Status } from "./incidents";
import { CATEGORIES, type Category } from "./runbooks";

export type SimilarIncident = {
  id: string;
  number: number;
  title: string;
  status: Status;
  score: number; // 1 − cosine distance, 0 to 1
  category: Category | null; // from the latest approved runbook, if any
};

type Answer = { ready: boolean; incidents: SimilarIncident[] };

/** loading: first ask; waiting: the incident is not embedded yet; late: still not after ~30 s. */
export type Similar = {
  state: "loading" | "waiting" | "late" | "failed" | "ready";
  incidents: SimilarIncident[];
};

const WAIT_MS = 3000;
const TRIES = 10; // the worker embeds every 5 s, so 30 s is ample

/** "91% match, root cause: Configuration": the score in words, never colour alone. */
export function match(incident: SimilarIncident): string {
  const percent = `${Math.round(incident.score * 100)}% match`;
  return incident.category ? `${percent}, root cause: ${CATEGORIES[incident.category]}` : percent;
}

/** Past incidents most like this one, asking again while its own embedding is still being made. */
export function useSimilar(incidentId: string, version = 0): Similar {
  const [similar, setSimilar] = useState<Similar>({ state: "loading", incidents: [] });

  useEffect(() => {
    let current = true; // a slower, older answer must not overwrite a newer one
    let timer: ReturnType<typeof setTimeout> | undefined;
    const ask = (tries: number): Promise<void> =>
      getJson<Answer>(`/incidents/${incidentId}/similar`)
        .then((found) => {
          if (!current) return;
          if (found.ready) setSimilar({ state: "ready", incidents: found.incidents });
          else if (tries >= TRIES) setSimilar({ state: "late", incidents: [] });
          else {
            setSimilar((was) => (was.state === "ready" ? was : { state: "waiting", incidents: [] }));
            timer = setTimeout(() => ask(tries + 1), WAIT_MS);
          }
        })
        .catch(() => {
          if (current) setSimilar({ state: "failed", incidents: [] });
        });
    ask(1);
    return () => {
      current = false;
      clearTimeout(timer);
    };
  }, [incidentId, version]);

  return similar;
}
