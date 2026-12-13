"use client";

import Link from "next/link";
import { useEffect, useId, useRef, useState } from "react";
import { deleteJson, formatTime, getJson, postJson, putJson } from "@/lib/api";
import { blank, writeQuery } from "@/lib/explore";
import { type Check, type CheckBody, CheckForm } from "./check-form";

const REFRESH_MS = 30_000;

/** The newest probe in words; never colour alone. */
function state(check: Check): string {
  if (!check.enabled) return "Paused";
  if (check.last_up === null) return "Not checked yet";
  if (check.last_up) return `Up, ${check.last_status} in ${check.last_ms} ms`;
  return `Down: ${check.last_error ?? "no answer"}`;
}

const percent = (value: number | null) => (value === null ? "No data yet" : `${value}%`);

/** The explorer charting this check's response time. */
function responseLink(check: Check): string {
  const query = {
    ...blank(check.service),
    metric: "uptime_response_ms",
    filter: `check.name=${check.name}`,
  };
  return `/explore?${new URLSearchParams({ q: writeQuery(query) })}`;
}

export default function UptimePage() {
  const id = useId();
  const editor = useRef<HTMLDialogElement>(null);
  const confirm = useRef<HTMLDialogElement>(null);
  const [checks, setChecks] = useState<Check[] | null>(null);
  const [services, setServices] = useState<string[]>([]);
  // The check open in the editor: null for a new one, undefined while the editor is shut.
  const [editing, setEditing] = useState<Check | null | undefined>(undefined);
  const [deleting, setDeleting] = useState<Check | null>(null);
  const [message, setMessage] = useState("");

  const load = () =>
    getJson<Check[]>("/uptime-checks")
      .then(setChecks)
      .catch((reason) => setMessage(String(reason)));

  useEffect(() => {
    load();
    getJson<string[]>("/services")
      .then(setServices)
      .catch(() => setServices([]));
    // Probes land every 30 s at the fastest; rows keep their place, so nothing jumps.
    const timer = setInterval(load, REFRESH_MS);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    if (editing !== undefined) editor.current?.showModal();
  }, [editing]);

  async function save(body: CheckBody) {
    const saved = editing
      ? await putJson<Check>(`/uptime-checks/${editing.id}`, body)
      : await postJson<Check>("/uptime-checks", body);
    editor.current?.close();
    setMessage(
      editing
        ? `Saved ${saved.name}; it is probed again now.`
        : `Created ${saved.name}; its first probe runs within seconds.`,
    );
    await load();
  }

  return (
    <main className="shell wide" data-theme="ops">
      <h1>Uptime</h1>
      <p>
        URLs probed on a schedule. Each result is also a metric, uptime_up and uptime_response_ms,
        for charts, dashboards and alert rules.
      </p>
      <button type="button" onClick={() => setEditing(null)}>
        New check
      </button>
      <p role="status">{message}</p>

      <section aria-labelledby={`${id}-list`}>
        <h2 id={`${id}-list`}>Checks</h2>
        {checks === null ? null : checks.length === 0 ? (
          <p>No uptime checks yet.</p>
        ) : (
          <div className="table-wrapper" role="region" aria-labelledby={`${id}-list`} tabIndex={0}>
            <table>
              <thead>
                <tr>
                  <th scope="col">Check</th>
                  <th scope="col">Service</th>
                  <th scope="col">Now</th>
                  <th scope="col">Last 24 h</th>
                  <th scope="col">Last 7 days</th>
                  <th scope="col">Actions</th>
                </tr>
              </thead>
              <tbody>
                {checks.map((check) => (
                  <tr key={check.id}>
                    <th scope="row">
                      {check.name}
                      <br />
                      <small>
                        <code>{check.url}</code>
                      </small>
                    </th>
                    <td>{check.service}</td>
                    <td>
                      {state(check)}
                      {check.last_checked_at && (
                        <>
                          <br />
                          <small>at {formatTime(check.last_checked_at)}</small>
                        </>
                      )}
                    </td>
                    <td>{percent(check.uptime_24h)}</td>
                    <td>{percent(check.uptime_7d)}</td>
                    <td>
                      <div className="filters">
                        <Link
                          href={responseLink(check)}
                          aria-label={`Response time of ${check.name}`}
                        >
                          Response time
                        </Link>
                        <button
                          type="button"
                          aria-label={`Edit ${check.name}`}
                          onClick={() => setEditing(check)}
                        >
                          Edit
                        </button>
                        <button
                          type="button"
                          aria-label={`Delete ${check.name}`}
                          onClick={() => {
                            setDeleting(check);
                            confirm.current?.showModal();
                          }}
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <dialog ref={editor} className="rule-editor" onClose={() => setEditing(undefined)}>
        {editing !== undefined && (
          <CheckForm
            key={editing?.id ?? "new"}
            check={editing}
            services={services}
            onSave={save}
            onCancel={() => editor.current?.close()}
          />
        )}
      </dialog>

      <dialog
        ref={confirm}
        aria-labelledby={`${id}-confirm`}
        onClose={async (e) => {
          const target = deleting;
          const confirmed = e.currentTarget.returnValue === "delete";
          e.currentTarget.returnValue = "";
          if (!confirmed || !target) return;
          try {
            await deleteJson(`/uptime-checks/${target.id}`);
            setMessage(`Deleted ${target.name}.`);
            await load();
          } catch (reason) {
            setMessage(String(reason));
          }
        }}
      >
        <h1 id={`${id}-confirm`}>Delete {deleting?.name}?</h1>
        <p>It stops being probed. Its past results stay in the metrics.</p>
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
