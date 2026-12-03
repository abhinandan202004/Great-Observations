"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { type ChangeEvent, type FormEvent, useEffect, useId, useRef, useState } from "react";
import { formatTime, getJson, postJson } from "@/lib/api";
import { imported, type Summary } from "@/lib/dashboards";
import { useUserInvalid } from "@/lib/user-invalid";

export default function DashboardsPage() {
  const id = useId();
  const router = useRouter();
  const form = useRef<HTMLFormElement>(null);
  const [dashboards, setDashboards] = useState<Summary[] | null>(null);
  const [error, setError] = useState("");
  useUserInvalid(form);

  useEffect(() => {
    getJson<Summary[]>("/dashboards")
      .then(setDashboards)
      .catch((reason) => setError(String(reason)));
  }, []);

  async function create(saved: unknown) {
    try {
      const made = await postJson<{ id: string }>("/dashboards", saved);
      router.push(`/dashboards/${made.id}?edit=1`);
    } catch (reason) {
      setError(String(reason));
    }
  }

  function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    create({ title: new FormData(event.currentTarget).get("title"), panels: [] });
  }

  async function importFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = ""; // choosing the same file again still imports it
    if (!file) return;
    try {
      await create(imported(await file.text()));
    } catch (reason) {
      setError(reason instanceof SyntaxError ? "This file is not valid JSON." : String(reason));
    }
  }

  return (
    <main className="shell wide" data-theme="ops">
      <h1>Dashboards</h1>
      {error && <p role="alert">{error}</p>}

      {dashboards && (
        <section aria-labelledby={`${id}-all`}>
          <h2 id={`${id}-all`}>All dashboards</h2>
          <div className="table-wrapper" role="region" aria-labelledby={`${id}-all`} tabIndex={0}>
            <table>
              <thead>
                <tr>
                  <th scope="col">Dashboard</th>
                  <th scope="col">By</th>
                  <th scope="col">Changed</th>
                </tr>
              </thead>
              <tbody>
                {dashboards.map((d) => (
                  <tr key={d.id}>
                    <th scope="row">
                      <Link href={`/dashboards/${d.id}`}>{d.title}</Link>
                    </th>
                    <td>{d.owner ?? "Prebuilt"}</td>
                    <td>{formatTime(d.updated_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <section aria-labelledby={`${id}-new`}>
        <h2 id={`${id}-new`}>New dashboard</h2>
        <form ref={form} className="filters" onSubmit={add} aria-labelledby={`${id}-new`}>
          <div className="field">
            <label htmlFor={`${id}-title`}>Title</label>
            <input
              id={`${id}-title`}
              name="title"
              required
              maxLength={100}
              data-error={`${id}-title-error`}
            />
            <p id={`${id}-title-error`} className="error-msg">
              <span role="img" aria-label="Error" className="error-icon" /> Give the dashboard a
              title.
            </p>
          </div>
          <button type="submit">Create</button>
        </form>
        <div className="field">
          <label htmlFor={`${id}-import`}>Or import an exported dashboard</label>
          <input
            id={`${id}-import`}
            type="file"
            accept="application/json,.json"
            onChange={importFile}
          />
        </div>
      </section>
    </main>
  );
}
