"use client";

import { useEffect, useState } from "react";
import { getJson, putJson } from "@/lib/api";

type Score = {
  provider: string;
  model: string | null;
  predictions: number;
  failed: number;
  scored: number; // incidents with an approved runbook to judge against
  top1: number;
  top3: number;
};

type Settings = {
  mode: "shadow" | "live";
  target_top3: number;
  target_scored: number;
  providers: Score[]; // the provider answering now first
  live_allowed: boolean;
};

/** "12 of 20 (60%)", or "none scored yet". */
function share(hits: number, scored: number): string {
  return scored ? `${hits} of ${scored} (${Math.round((hits / scored) * 100)}%)` : "none scored yet";
}

/** The accuracy gate in words, with how far the provider answering now has got. */
function gate(settings: Settings): string {
  const target = `Everyone sees suggestions only once the approved root cause is in the top three for ${Math.round(
    settings.target_top3 * 100,
  )}% of at least ${settings.target_scored} scored incidents.`;
  const now = settings.providers[0];
  return now ? `${target} ${now.provider} so far: ${share(now.top3, now.scored)}.` : `${target} No suggestions yet.`;
}

export default function AiSettingsPage() {
  const [settings, setSettings] = useState<Settings | null>(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    getJson<Settings>("/ai-settings")
      .then(setSettings)
      .catch((reason) => setMessage(String(reason)));
  }, []);

  async function switchMode(live: boolean) {
    if (busy) return;
    setBusy(true);
    try {
      setSettings(await putJson<Settings>("/ai-settings", { mode: live ? "live" : "shadow" }));
      setMessage(
        live
          ? "Suggestions now show to everyone who sees incident detail."
          : "Shadow mode: suggestions are stored and shown to Admins only.",
      );
    } catch (reason) {
      setMessage(reason instanceof Error ? reason.message : String(reason));
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="shell wide">
      <h1>AI suggestions</h1>
      <p className="prose">
        Every new incident gets ranked root causes from the evidence around it. They are scored
        against the root cause of the runbook approved when the incident closes.
      </p>
      <p role="status">{message}</p>

      {settings && (
        <>
          <label className="switch">
            {/* Native switch where supported (Safari); elsewhere an ordinary checkbox, same meaning. */}
            <input
              type="checkbox"
              {...({ switch: "" } as object)}
              checked={settings.mode === "live"}
              aria-describedby="ai-gate"
              aria-disabled={busy || undefined}
              onChange={(event) => switchMode(event.currentTarget.checked)}
            />
            Show suggestions to everyone (off: shadow mode, Admins only)
          </label>
          <p id="ai-gate" className="status">
            {gate(settings)}
          </p>

          {settings.providers.length === 0 ? (
            <p className="status">No incident has been analysed yet.</p>
          ) : (
            <div className="table-wrapper" role="region" aria-labelledby="ai-caption" tabIndex={0}>
              <table>
                <caption id="ai-caption">Accuracy by provider, the one answering now first</caption>
                <thead>
                  <tr>
                    <th>Provider</th>
                    <th>Model</th>
                    <th>Analysed</th>
                    <th>Failed</th>
                    <th>Scored</th>
                    <th>Right first</th>
                    <th>Right in top three</th>
                  </tr>
                </thead>
                <tbody>
                  {settings.providers.map((p) => (
                    <tr key={p.provider}>
                      <th scope="row">{p.provider}</th>
                      <td>{p.model ?? "none (offline)"}</td>
                      <td>{p.predictions}</td>
                      <td>{p.failed}</td>
                      <td>{p.scored}</td>
                      <td>{share(p.top1, p.scored)}</td>
                      <td>{share(p.top3, p.scored)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </main>
  );
}
