"use client";

import { useParams, useRouter } from "next/navigation";
import { type FormEvent, useEffect, useId, useRef, useState } from "react";
import { QueryRow } from "@/app/explore/query-row";
import { TimePicker, useSearch, useWindow } from "@/app/time-picker";
import { call, deleteJson, getJson, postJson } from "@/lib/api";
import {
  body,
  type Dashboard,
  fromStored,
  MAX_PANELS,
  PANEL_KINDS,
  type Panel,
  type PanelKind,
  type StoredDashboard,
  substitute,
  type Values,
  variablesOf,
} from "@/lib/dashboards";
import { blank, MAX_QUERIES, type Query } from "@/lib/explore";
import type { HostSummary } from "@/lib/hosts";
import { move } from "@/lib/oncall";
import { useUserInvalid } from "@/lib/user-invalid";
import { PanelView } from "./panel";

// Each panel being edited keeps one key, so moving it moves its node and focus stays put.
type Editing = Panel & { key: number };
type Draft = { title: string; panels: Editing[] };

export function DashboardView() {
  const id = useParams<{ id: string }>().id;
  const uid = useId();
  const router = useRouter();
  const [params, update] = useSearch();
  const [window, tick] = useWindow(params);
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [draft, setDraft] = useState<Draft | null>(null);
  const [services, setServices] = useState<string[]>([]);
  const [hosts, setHosts] = useState<string[]>([]);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const form = useRef<HTMLFormElement>(null);
  const confirm = useRef<HTMLDialogElement>(null);
  const nextKey = useRef(0);
  useUserInvalid(form);

  const edit = (d: Dashboard) =>
    setDraft({ title: d.title, panels: d.panels.map((p) => ({ ...p, key: nextKey.current++ })) });

  useEffect(() => {
    // All three at once, and the panels drawn only then: a panel drawn before the hosts are
    // known would query `$host` literally, and query again once they arrive.
    Promise.all([
      getJson<StoredDashboard>(`/dashboards/${id}`),
      getJson<string[]>("/services").catch(() => []),
      getJson<HostSummary[]>("/hosts").catch(() => []),
    ])
      .then(([stored, services, hosts]) => {
        const loaded = fromStored(stored);
        setServices(services);
        setHosts(hosts.map((h) => h.name));
        setDashboard(loaded);
        // A dashboard just created or duplicated opens ready to edit.
        if (new URLSearchParams(location.search).get("edit") === "1" && loaded.can_edit)
          edit(loaded);
      })
      .catch((reason) => setError(String(reason)));
  }, [id]);

  if (!dashboard) {
    return (
      <main className="shell wide" data-theme="ops">
        {error ? <p role="alert">{error}</p> : <p className="status">Loading…</p>}
      </main>
    );
  }

  const panels = draft?.panels ?? dashboard.panels;
  const used = variablesOf(panels);
  const values: Values = {
    service: params.get("var-service") || services[0],
    host: params.get("var-host") || hosts[0],
  };
  const choices = { service: services, host: hosts };

  function change(index: number, panel: Partial<Panel>) {
    setDraft((d) => d && { ...d, panels: d.panels.map((p, i) => (i === index ? { ...p, ...panel } : p)) });
  }
  function shift(index: number, by: -1 | 1) {
    if (!draft) return;
    const to = index + by;
    if (to < 0 || to >= draft.panels.length) return;
    setDraft({ ...draft, panels: move(draft.panels, index, to) });
    setStatus(`${draft.panels[index].title} moved to position ${to + 1} of ${draft.panels.length}.`);
  }
  function addPanel() {
    if (!draft) return;
    const panel: Editing = {
      key: nextKey.current++,
      title: "New panel",
      kind: "line",
      queries: [blank(services[0])],
    };
    setDraft({ ...draft, panels: [...draft.panels, panel] });
    setStatus(`Panel ${draft.panels.length + 1} added.`);
  }

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!draft) return;
    try {
      const saved = await call<StoredDashboard>(
        "PUT",
        `/dashboards/${id}`,
        body(draft.title, draft.panels),
      );
      setDashboard(fromStored(saved));
      setDraft(null);
      update({ edit: null });
      setError("");
      setStatus("Saved.");
    } catch (reason) {
      setError(String(reason));
    }
  }

  async function duplicate() {
    try {
      const copy = await postJson<StoredDashboard>(
        "/dashboards",
        body(`${dashboard!.title} copy`, dashboard!.panels),
      );
      router.push(`/dashboards/${copy.id}?edit=1`);
    } catch (reason) {
      setError(String(reason));
    }
  }

  function exportFile() {
    const file = new Blob([JSON.stringify(body(dashboard!.title, dashboard!.panels), null, 2)], {
      type: "application/json",
    });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(file);
    link.download = `${dashboard!.title.replace(/[^\w-]+/g, "-").toLowerCase()}.json`;
    link.click();
    URL.revokeObjectURL(link.href);
  }

  const pickers = (
    <>
      {used.map((name) => (
        <label key={name}>
          {name === "service" ? "Service" : "Host"}
          <select
            value={values[name] ?? ""}
            onChange={(e) => update({ [`var-${name}`]: e.target.value })}
          >
            {choices[name].map((choice) => (
              <option key={choice}>{choice}</option>
            ))}
          </select>
        </label>
      ))}
    </>
  );

  return (
    <main className="shell wide" data-theme="ops">
      <h1>{dashboard.title}</h1>
      <p className="status">
        {dashboard.owner ? `By ${dashboard.owner}.` : "Prebuilt."}{" "}
        {dashboard.can_edit ? "" : "You may duplicate it to make your own changes."}
      </p>
      <p role="status" className="visually-hidden">
        {status}
      </p>
      {error && <p role="alert">{error}</p>}

      {!draft && (
        <>
          <div className="filters">
            {dashboard.can_edit && (
              <button type="button" onClick={() => edit(dashboard)}>
                Edit
              </button>
            )}
            <button type="button" onClick={duplicate}>
              Duplicate
            </button>
            <button type="button" onClick={exportFile}>
              Export
            </button>
            {dashboard.can_edit && (
              <button type="button" onClick={() => confirm.current?.showModal()}>
                Delete
              </button>
            )}
          </div>
          <TimePicker window={window} update={update} />
          {used.length > 0 && <div className="filters">{pickers}</div>}
          {panels.length ? (
            <div className="panels">
              {panels.map((panel, index) => (
                <PanelView
                  key={index}
                  panel={{ ...panel, queries: panel.queries.map((q) => substitute(q, values)) }}
                  window={window}
                  tick={tick}
                  onZoom={(from, to) =>
                    update({ from: from.toISOString(), to: to.toISOString() })
                  }
                />
              ))}
            </div>
          ) : (
            <p>No panels yet.{dashboard.can_edit ? " Choose Edit to add one." : ""}</p>
          )}
        </>
      )}

      {draft && (
        <form ref={form} className="stack" onSubmit={save} aria-label="Edit dashboard">
          <div className="field">
            <label htmlFor={`${uid}-title`}>Dashboard title</label>
            <input
              id={`${uid}-title`}
              data-error={`${uid}-title-error`}
              required
              maxLength={100}
              value={draft.title}
              onChange={(e) => setDraft({ ...draft, title: e.target.value })}
            />
            <p id={`${uid}-title-error`} className="error-msg">
              <span role="img" aria-label="Error" className="error-icon" /> Give the dashboard a
              title.
            </p>
          </div>
          {used.length > 0 && <div className="filters">{pickers}</div>}

          {draft.panels.map((panel, index) => (
            <fieldset key={panel.key} className="panel">
              <legend>
                Panel {index + 1}: {panel.title}
              </legend>
              <div className="filters">
                <label>
                  Title
                  <input
                    required
                    maxLength={100}
                    data-error={`${uid}-${panel.key}-error`}
                    value={panel.title}
                    onChange={(e) => change(index, { title: e.target.value })}
                  />
                  <span id={`${uid}-${panel.key}-error`} className="error-msg">
                    <span role="img" aria-label="Error" className="error-icon" /> Give the panel a
                    title.
                  </span>
                </label>
                <label>
                  Shows as
                  <select
                    value={panel.kind}
                    onChange={(e) => change(index, { kind: e.target.value as PanelKind })}
                  >
                    {PANEL_KINDS.map(([value, label]) => (
                      <option key={value} value={value}>
                        {label}
                      </option>
                    ))}
                  </select>
                </label>
                {panel.kind === "gauge" && (
                  <label>
                    Gauge maximum
                    <input
                      type="number"
                      min={0.001}
                      step="any"
                      required
                      value={panel.max ?? 100}
                      onChange={(e) => change(index, { max: Number(e.target.value) })}
                    />
                  </label>
                )}
              </div>
              {panel.queries.map((query, q) => (
                <QueryRow
                  key={q}
                  index={q}
                  query={query}
                  services={["$service", ...services]}
                  source={substitute(query, values).service}
                  extraFilters={["host.name=$host"]}
                  error=""
                  onChange={(next: Query) =>
                    change(index, { queries: panel.queries.map((old, i) => (i === q ? next : old)) })
                  }
                  onRemove={
                    panel.queries.length > 1
                      ? () => change(index, { queries: panel.queries.filter((_, i) => i !== q) })
                      : undefined
                  }
                />
              ))}
              <div className="filters">
                <button
                  type="button"
                  disabled={panel.queries.length >= MAX_QUERIES}
                  onClick={() =>
                    change(index, { queries: [...panel.queries, blank(panel.queries[0].service)] })
                  }
                >
                  Add query
                </button>
                <button
                  type="button"
                  aria-label={`Move up ${panel.title}`}
                  disabled={index === 0}
                  onClick={() => shift(index, -1)}
                >
                  Move up
                </button>
                <button
                  type="button"
                  aria-label={`Move down ${panel.title}`}
                  disabled={index === draft.panels.length - 1}
                  onClick={() => shift(index, 1)}
                >
                  Move down
                </button>
                <button
                  type="button"
                  aria-label={`Remove ${panel.title}`}
                  onClick={() => {
                    setDraft({ ...draft, panels: draft.panels.filter((_, i) => i !== index) });
                    setStatus(`${panel.title} removed.`);
                  }}
                >
                  Remove panel
                </button>
              </div>
            </fieldset>
          ))}

          <div className="filters">
            <button type="button" disabled={draft.panels.length >= MAX_PANELS} onClick={addPanel}>
              Add panel
            </button>
            <button type="submit">Save</button>
            <button
              type="button"
              onClick={() => {
                setDraft(null);
                update({ edit: null });
              }}
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      <dialog
        ref={confirm}
        aria-labelledby={`${uid}-confirm`}
        onClose={(e) => {
          if (e.currentTarget.returnValue === "delete")
            deleteJson(`/dashboards/${id}`)
              .then(() => router.push("/dashboards"))
              .catch((reason) => setError(String(reason)));
          e.currentTarget.returnValue = "";
        }}
      >
        <h1 id={`${uid}-confirm`}>Delete {dashboard.title}?</h1>
        <p>It is gone for everyone. Export it first to keep a copy.</p>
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
