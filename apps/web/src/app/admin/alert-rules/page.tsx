"use client";

import { useEffect, useState } from "react";
import { getJson, postJson, putJson } from "@/lib/api";

type Rule = {
  id: string;
  name: string;
  service: string;
  metric: string;
  kind: "threshold" | "anomaly";
  comparator: "above" | "below" | "either";
  threshold: number | null;
  duration_seconds: number;
  severity: string;
  enabled: boolean;
  auto: boolean;
};

type Proposal = {
  id: string;
  rule_id: string;
  rule: string;
  current: number;
  threshold: number;
  basis: string;
};

type Settings = { auto_anomaly: boolean };

/** What the rule fires on, in words. */
function condition(rule: Rule): string {
  if (rule.threshold === null) {
    return rule.comparator === "either"
      ? "outside its learned range"
      : `${rule.comparator} its learned range`;
  }
  return `${rule.comparator} ${rule.threshold} for ${rule.duration_seconds} s`;
}

export default function AlertRulesPage() {
  const [rules, setRules] = useState<Rule[] | null>(null);
  const [proposals, setProposals] = useState<Proposal[]>([]);
  const [auto, setAuto] = useState(false);
  const [busy, setBusy] = useState(""); // what a request is running for: "auto", a rule or a proposal id
  const [message, setMessage] = useState("");

  useEffect(() => {
    Promise.all([
      getJson<Rule[]>("/alert-rules"),
      getJson<Proposal[]>("/threshold-proposals"),
      getJson<Settings>("/alerting-settings"),
    ])
      .then(([rules, proposals, settings]) => {
        setRules(rules);
        setProposals(proposals);
        setAuto(settings.auto_anomaly);
      })
      .catch((reason) => setMessage(String(reason)));
  }, []);

  /** Run one request at a time; its outcome, or its error, is announced in the status line. */
  async function act(id: string, run: () => Promise<string>) {
    if (busy) return;
    setBusy(id);
    try {
      setMessage(await run());
    } catch (reason) {
      setMessage(String(reason));
    } finally {
      setBusy("");
    }
  }

  const switchAuto = (on: boolean) =>
    act("auto", async () => {
      const saved = await putJson<Settings>("/alerting-settings", { auto_anomaly: on });
      setAuto(saved.auto_anomaly);
      return saved.auto_anomaly
        ? "Every metric is now watched for anomalies."
        : "Only metrics with a rule are watched now.";
    });

  const suggest = (rule: Rule) =>
    act(rule.id, async () => {
      const proposal = await postJson<Proposal>(`/alert-rules/${rule.id}/proposals`, {});
      setProposals((all) => [...all.filter((p) => p.rule_id !== rule.id), proposal]);
      return `Proposed ${proposal.threshold} for ${rule.name}. It waits for approval below.`;
    });

  const decide = (proposal: Proposal, decision: "approve" | "reject") =>
    act(proposal.id, async () => {
      await postJson(`/threshold-proposals/${proposal.id}/${decision}`, {});
      setProposals((all) => all.filter((p) => p.id !== proposal.id));
      if (decision === "reject") return `Kept ${proposal.rule} at ${proposal.current}.`;
      setRules((all) =>
        all?.map((r) => (r.id === proposal.rule_id ? { ...r, threshold: proposal.threshold } : r)) ??
        null,
      );
      return `${proposal.rule} now fires at ${proposal.threshold}.`;
    });

  return (
    <main className="shell wide" data-theme="ops">
      <h1>Alert rules</h1>
      <p role="status">{message}</p>

      <label className="switch">
        {/* Native switch where supported (Safari); elsewhere an ordinary checkbox, same meaning. */}
        <input
          type="checkbox"
          {...({ switch: "" } as object)}
          checked={auto}
          aria-disabled={busy === "auto" || undefined}
          onChange={(event) => switchAuto(event.currentTarget.checked)}
        />
        Watch every metric automatically (anomalies on metrics without a rule become P4 drafts)
      </label>

      {rules && (
        <div className="table-wrapper" role="region" aria-labelledby="rules-caption" tabIndex={0}>
          <table>
            <caption id="rules-caption">Rules</caption>
            <thead>
              <tr>
                <th>Rule</th>
                <th>Watches</th>
                <th>Fires when</th>
                <th>Severity</th>
                <th>State</th>
                <th>Threshold</th>
              </tr>
            </thead>
            <tbody>
              {rules.map((rule) => (
                <tr key={rule.id}>
                  <th scope="row">
                    {rule.name} {rule.auto && <span className="tag">Auto</span>}
                  </th>
                  <td>
                    {rule.metric} on {rule.service}
                  </td>
                  <td>{condition(rule)}</td>
                  <td>{rule.severity}</td>
                  <td>{rule.enabled ? "Enabled" : "Disabled"}</td>
                  <td>
                    {rule.kind === "threshold" && (
                      <button
                        type="button"
                        aria-label={`Suggest a threshold for ${rule.name}`}
                        aria-disabled={busy === rule.id || undefined}
                        onClick={() => suggest(rule)}
                      >
                        Suggest
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <h2>Waiting for approval</h2>
      {proposals.length === 0 ? (
        <p className="status">No threshold proposals are waiting.</p>
      ) : (
        <ul className="stack">
          {proposals.map((proposal) => (
            <li key={proposal.id}>
              <strong>{proposal.rule}</strong>: {proposal.current} → {proposal.threshold}{" "}
              <span className="status">({proposal.basis})</span>{" "}
              <button
                type="button"
                aria-label={`Approve ${proposal.threshold} for ${proposal.rule}`}
                aria-disabled={busy === proposal.id || undefined}
                onClick={() => decide(proposal, "approve")}
              >
                Approve
              </button>{" "}
              <button
                type="button"
                aria-label={`Reject the proposal for ${proposal.rule}`}
                aria-disabled={busy === proposal.id || undefined}
                onClick={() => decide(proposal, "reject")}
              >
                Reject
              </button>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
