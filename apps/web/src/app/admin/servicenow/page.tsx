"use client";

import Link from "next/link";
import { useEffect, useId, useState } from "react";
import { formatTime, getJson, postJson, putJson } from "@/lib/api";

type Issue = {
  incident_id: string;
  number: number;
  title: string;
  status: string;
  record_number: string | null;
  record_url: string | null;
  sync: "ended_there" | "failing";
  last_error: string | null;
  next_attempt_at: string;
};
type ServiceNow = {
  instance: string | null;
  enabled: boolean;
  checked_at: string | null;
  last_error: string | null;
  synced: number;
  waiting: number;
  issues: Issue[];
};

export default function ServiceNowPage() {
  const id = useId();
  const [sync, setSync] = useState<ServiceNow | null>(null);
  const [message, setMessage] = useState("");

  useEffect(() => {
    getJson<ServiceNow>("/servicenow")
      .then(setSync)
      .catch((reason) => setMessage(String(reason)));
  }, []);

  async function act(done: string, work: () => Promise<ServiceNow>) {
    try {
      setSync(await work());
      setMessage(done);
    } catch (reason) {
      setMessage(String(reason));
    }
  }

  return (
    <main className="shell wide">
      <h1>ServiceNow</h1>
      <p>
        While this is on, each new incident gets a ServiceNow record, and status changes travel
        both ways. ServiceNow can resolve or reopen an incident here, but closing one always needs
        an approved runbook.
      </p>
      <p role="status">{message}</p>

      {sync && (
        <>
          <label className="check">
            <input
              type="checkbox"
              checked={sync.enabled}
              disabled={!sync.instance && !sync.enabled}
              aria-describedby={`${id}-sends`}
              onChange={(e) => {
                const enabled = e.target.checked;
                act(
                  enabled
                    ? "On. Incidents raised from now on are sent to ServiceNow."
                    : "Off. Nothing is sent or read until it is on again.",
                  () => putJson<ServiceNow>("/servicenow", { enabled }),
                );
              }}
            />
            Synchronise incidents with ServiceNow
          </label>
          <p id={`${id}-sends`}>
            {sync.instance ? (
              <>
                Sends each incident’s title, impact, description, severity, service and link to{" "}
                <code>{sync.instance}</code>.
              </>
            ) : (
              <>
                No instance is set up. Add <code>SERVICENOW_URL</code>, <code>SERVICENOW_USER</code>{" "}
                and <code>SERVICENOW_PASSWORD</code> to <code>.env</code>, then restart the stack.
              </>
            )}
          </p>

          <h2>State</h2>
          {sync.enabled && sync.last_error && <p>Failing, retrying: {sync.last_error}</p>}
          <p>
            {sync.synced} in step, {sync.waiting} waiting to be sent.{" "}
            {sync.checked_at
              ? `Last successful check ${formatTime(sync.checked_at)}.`
              : "Not checked yet."}
          </p>

          <section aria-labelledby={`${id}-issues`}>
            <h2 id={`${id}-issues`}>Needs attention</h2>
            {sync.issues.length === 0 ? (
              <p>Nothing is failing or out of step.</p>
            ) : (
              <div
                className="table-wrapper"
                role="region"
                aria-labelledby={`${id}-issues`}
                tabIndex={0}
              >
                <table>
                  <thead>
                    <tr>
                      <th scope="col">Incident</th>
                      <th scope="col">ServiceNow record</th>
                      <th scope="col">Problem</th>
                      <th scope="col">Next try</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sync.issues.map((issue) => (
                      <tr key={issue.incident_id}>
                        <th scope="row">
                          <Link href={`/incidents/${issue.incident_id}`}>
                            #{issue.number} {issue.title}
                          </Link>
                        </th>
                        <td>
                          {issue.record_url ? (
                            <a href={issue.record_url}>{issue.record_number}</a>
                          ) : (
                            "Not created yet"
                          )}
                        </td>
                        <td>
                          {issue.sync === "ended_there"
                            ? `Closed or cancelled there, still ${issue.status} here`
                            : issue.last_error}
                        </td>
                        <td>
                          {issue.sync === "ended_there" ? (
                            "Ends when it closes here"
                          ) : (
                            <>
                              {formatTime(issue.next_attempt_at)}{" "}
                              <button
                                type="button"
                                disabled={!sync.enabled}
                                aria-label={`Retry #${issue.number} now`}
                                onClick={() =>
                                  act(`#${issue.number} is sent again on the next pass.`, () =>
                                    postJson(`/servicenow/${issue.incident_id}/retry`, {}),
                                  )
                                }
                              >
                                Retry now
                              </button>
                            </>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      )}
    </main>
  );
}
