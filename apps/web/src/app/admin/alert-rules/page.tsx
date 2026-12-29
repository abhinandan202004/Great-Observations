"use client";

import Link from "next/link";
import { useEffect, useId, useRef, useState } from "react";
import { deleteJson, getJson, postJson, putJson } from "@/lib/api";
import { askAi } from "@/lib/ask-ai";
import { type Rule, type RuleBody, RuleForm } from "./rule-form";

type Proposal = {
  id: string;
  rule_id: string;
  rule: string;
  current: number;
  threshold: number;
  basis: string;
};

type Settings = { auto_anomaly: boolean };

/** A window or wait in words: seconds while short, minutes after. */
function span(seconds: number): string {
  return seconds < 120 ? `${seconds} s` : `${Math.round(seconds / 60)} min`;
}

/** What the rule fires on, in words. */
function condition(rule: Rule): string {
  if (rule.kind === "slo") return "its error budget burns too fast";
  if (rule.kind === "absence") return `no data for ${span(rule.duration_seconds)}`;
  if (rule.kind === "log") {
    const levels = rule.log_levels.length ? `${rule.log_levels.join(" or ")} ` : "";
    const text = rule.log_query ? ` matching “${rule.log_query}”` : "";
    return `more than ${rule.threshold} ${levels}lines${text} in ${span(rule.duration_seconds)}`;
  }
  if (rule.threshold === null) {
    return rule.comparator === "either"
      ? "outside its learned range"
      : `${rule.comparator} its learned range`;
  }
  return `${rule.comparator} ${rule.threshold} for ${span(rule.duration_seconds)}`;
}

export default function AlertRulesPage() {
  const id = useId();
  const editor = useRef<HTMLDialogElement>(null);
  const confirm = useRef<HTMLDialogElement>(null);
  const [rules, setRules] = useState<Rule[] | null>(null);
  const [services, setServices] = useState<string[]>([]);
  // The rule open in the editor: null for a new one, undefined while the editor is shut.
  const [editing, setEditing] = useState<Rule | null | undefined>(undefined);
  const [deleting, setDeleting] = useState<Rule | null>(null);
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
    getJson<string[]>("/services")
      .then(setServices)
      .catch(() => setServices([]));
  }, []);

  // Open the dialog once the form for this rule is in it, so focus lands inside the form.
  useEffect(() => {
    if (editing !== undefined) editor.current?.showModal();
  }, [editing]);

  const reload = () => getJson<Rule[]>("/alert-rules").then(setRules);

  async function save(body: RuleBody) {
    const saved = editing
      ? await putJson<Rule>(`/alert-rules/${editing.id}`, body)
      : await postJson<Rule>("/alert-rules", body);
    editor.current?.close();
    setMessage(editing ? `Saved ${saved.name}.` : `Created ${saved.name}.`);
    await reload();
  }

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

  const suggestWithAi = (rule: Rule) =>
    act(rule.id, async () => {
      setMessage(`Asking the AI about ${rule.name}…`);
      const { output } = await askAi<{ threshold: number }>(`/alert-rules/${rule.id}/proposals/ai`);
      setProposals(await getJson<Proposal[]>("/threshold-proposals"));
      return `The AI proposed ${output.threshold} for ${rule.name}. It waits for approval below.`;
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

      <button type="button" onClick={() => setEditing(null)}>
        New rule
      </button>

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
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {rules.map((rule) => (
                <tr key={rule.id}>
                  <th scope="row">
                    {rule.name} {rule.auto && <span className="tag">Auto</span>}
                    {rule.slo_id && <span className="tag">From SLO</span>}
                  </th>
                  <td>
                    {rule.metric} on {rule.service}
                  </td>
                  <td>{condition(rule)}</td>
                  <td>{rule.severity}</td>
                  <td style={{ whiteSpace: "nowrap" }}>{rule.enabled ? "Enabled" : "Disabled"}</td>
                  <td>
                    {rule.slo_id ? (
                      // Its SLO owns it: the API refuses changes made here.
                      <Link
                        href={`/slos/${rule.slo_id}`}
                        aria-label={`Change ${rule.name} on its SLO`}
                      >
                        Change on its SLO
                      </Link>
                    ) : (
                      <>
                        <button
                          type="button"
                          aria-label={`Edit ${rule.name}`}
                          onClick={() => setEditing(rule)}
                        >
                          Edit
                        </button>{" "}
                        <button
                          type="button"
                          aria-label={`Delete ${rule.name}`}
                          onClick={() => {
                            setDeleting(rule);
                            confirm.current?.showModal();
                          }}
                        >
                          Delete
                        </button>{" "}
                        {rule.kind === "threshold" && (
                          <>
                            <button
                              type="button"
                              aria-label={`Suggest a threshold for ${rule.name}`}
                              aria-disabled={busy === rule.id || undefined}
                              onClick={() => suggest(rule)}
                            >
                              Suggest
                            </button>{" "}
                            <button
                              type="button"
                              aria-label={`Suggest with AI for ${rule.name}`}
                              aria-disabled={busy === rule.id || undefined}
                              onClick={() => suggestWithAi(rule)}
                            >
                              Suggest with AI
                            </button>
                          </>
                        )}
                      </>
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

      <dialog ref={editor} className="rule-editor" onClose={() => setEditing(undefined)}>
        {editing !== undefined && (
          <RuleForm
            key={editing?.id ?? "new"}
            rule={editing}
            services={services}
            onSave={save}
            onCancel={() => editor.current?.close()}
          />
        )}
      </dialog>

      <dialog
        ref={confirm}
        aria-labelledby={`${id}-confirm`}
        onClose={(e) => {
          const target = deleting;
          if (e.currentTarget.returnValue === "delete" && target) {
            act(target.id, async () => {
              await deleteJson(`/alert-rules/${target.id}`);
              await reload();
              return `Deleted ${target.name}.`;
            });
          }
          e.currentTarget.returnValue = "";
        }}
      >
        <h1 id={`${id}-confirm`}>Delete {deleting?.name}?</h1>
        <p>It stops firing. Drafts and incidents it made keep its name.</p>
        <form method="dialog" className="filters">
          <button value="cancel" autoFocus>
            Keep it
          </button>
          <button value="delete">Delete</button>
        </form>
      </dialog>
    </main>
  );
}
