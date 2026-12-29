"use client";

import { useEffect, useState } from "react";
import { getJson } from "./api";
import type { Category } from "./runbooks";

export type Vote = "up" | "down";

export type Evidence = {
  id: string; // a1, m1, l1, c1, r1: what the cause cites
  kind: "alert" | "metric" | "log" | "change" | "runbook";
  text: string;
  ref: string; // the metric, the log level, the service, or the past incident's id
};

export type Cause = {
  category: Category;
  confidence: number; // 0 to 1
  reason: string;
  evidence: Evidence[];
  my_vote: Vote | null;
};

/** shadow: hidden from this person; pending: not analysed yet; unavailable: the provider failed. */
export type Rca = {
  state: "shadow" | "pending" | "unavailable" | "ready";
  shadow: boolean; // shown only because an Admin is looking while in shadow mode
  prediction_id: string | null;
  provider: string | null;
  model: string | null;
  causes: Cause[];
};

export type Asked = Rca | { state: "loading" | "late" | "failed" };

const WAIT_MS = 3000;
const TRIES = 20; // the worker looks every 5 s; a model call can take most of a minute

/** The incident's ranked causes, asking again while the worker has not analysed it yet. */
export function useRca(incidentId: string, version = 0): Asked {
  const [rca, setRca] = useState<Asked>({ state: "loading" });

  useEffect(() => {
    let current = true; // a slower, older answer must not overwrite a newer one
    let timer: ReturnType<typeof setTimeout> | undefined;
    const ask = (tries: number): Promise<void> =>
      getJson<Rca>(`/incidents/${incidentId}/rca`)
        .then((found) => {
          if (!current) return;
          if (found.state !== "pending") setRca(found);
          else if (tries >= TRIES) setRca({ state: "late" });
          else {
            setRca((was) => (was.state === "ready" ? was : found));
            timer = setTimeout(() => ask(tries + 1), WAIT_MS);
          }
        })
        .catch(() => {
          if (current) setRca({ state: "failed" });
        });
    ask(1);
    return () => {
      current = false;
      clearTimeout(timer);
    };
  }, [incidentId, version]);

  return rca;
}

/** "the offline rule-based provider" or "claude, claude-opus-5-5": who made the suggestion. */
export function madeBy(rca: Pick<Rca, "provider" | "model">): string {
  if (rca.provider === "rules") return "the offline rule-based provider";
  return rca.model ? `${rca.provider}, ${rca.model}` : (rca.provider ?? "an unknown provider");
}
