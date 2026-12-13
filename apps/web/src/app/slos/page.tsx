"use client";

import Link from "next/link";
import { useEffect, useId, useRef, useState } from "react";
import { deleteJson, getJson, postJson, putJson } from "@/lib/api";
import { BudgetMeter } from "./budget";
import { type CheckChoice, type Slo, type SloBody, SloForm } from "./slo-form";

const REFRESH_MS = 60_000;

export default function SlosPage() {
  const id = useId();
  const editor = useRef<HTMLDialogElement>(null);
  const confirm = useRef<HTMLDialogElement>(null);
  const [slos, setSlos] = useState<Slo[] | null>(null);
  const [services, setServices] = useState<string[]>([]);
  const [checks, setChecks] = useState<CheckChoice[]>([]);
  // The SLO open in the editor: null for a new one, undefined while the editor is shut.
  const [editing, setEditing] = useState<Slo | null | undefined>(undefined);
  const [deleting, setDeleting] = useState<Slo | null>(null);
  const [message, setMessage] = useState("");

  const load = () =>
    getJson<Slo[]>("/slos")
      .then(setSlos)
      .catch((reason) => setMessage(String(reason)));

  useEffect(() => {
    load();
    getJson<string[]>("/services")
      .then(setServices)
      .catch(() => setServices([]));
    getJson<CheckChoice[]>("/uptime-checks")
      .then(setChecks)
      .catch(() => setChecks([]));
    // Counts land each minute; rows keep their place, so nothing jumps.
    const timer = setInterval(load, REFRESH_MS);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    if (editing !== undefined) editor.current?.showModal();
  }, [editing]);

  async function save(body: SloBody) {
    const saved = editing
      ? await putJson<Slo>(`/slos/${editing.id}`, body)
      : await postJson<Slo>("/slos", body);
    editor.current?.close();
    setMessage(
      editing
        ? `Saved ${saved.name}.`
        : `Created ${saved.name}; its counts fill in within a minute.`,
    );
    await load();
  }

  return (
    <main className="shell wide" data-theme="ops">
      <h1>Service level objectives</h1>
      <p>
        Each SLO is a share of good events promised over a rolling window. The rest is its error
        budget; an alert fires when the budget burns fast enough to run out early.
      </p>
      <button type="button" onClick={() => setEditing(null)}>
        New SLO
      </button>
      <p role="status">{message}</p>

      <section aria-labelledby={`${id}-list`}>
        <h2 id={`${id}-list`}>SLOs</h2>
        {slos === null ? null : slos.length === 0 ? (
          <p>No SLOs yet.</p>
        ) : (
          <div className="table-wrapper" role="region" aria-labelledby={`${id}-list`} tabIndex={0}>
            <table>
              <thead>
                <tr>
                  <th scope="col">SLO</th>
                  <th scope="col">Service</th>
                  <th scope="col">Attained</th>
                  <th scope="col">Budget left</th>
                  <th scope="col">Burn, last hour</th>
                  <th scope="col">State</th>
                  <th scope="col">Actions</th>
                </tr>
              </thead>
              <tbody>
                {slos.map((slo) => (
                  <tr key={slo.id}>
                    <th scope="row">
                      <Link href={`/slos/${slo.id}`}>{slo.name}</Link>
                      <br />
                      <small>{slo.objective}</small>
                    </th>
                    <td>{slo.service}</td>
                    <td>{slo.attainment === null ? "No events yet" : `${slo.attainment}%`}</td>
                    <td>
                      <BudgetMeter slo={slo} />
                    </td>
                    <td>{slo.burn_1h}×</td>
                    <td>{slo.state}</td>
                    <td>
                      <div className="filters">
                        <button
                          type="button"
                          aria-label={`Edit ${slo.name}`}
                          onClick={() => setEditing(slo)}
                        >
                          Edit
                        </button>
                        <button
                          type="button"
                          aria-label={`Delete ${slo.name}`}
                          onClick={() => {
                            setDeleting(slo);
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
          <SloForm
            key={editing?.id ?? "new"}
            slo={editing}
            services={services}
            checks={checks}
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
            await deleteJson(`/slos/${target.id}`);
            setMessage(`Deleted ${target.name}.`);
            await load();
          } catch (reason) {
            setMessage(String(reason));
          }
        }}
      >
        <h1 id={`${id}-confirm`}>Delete {deleting?.name}?</h1>
        <p>Its counts are removed and its burn alert retired. Past alerts stay.</p>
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
