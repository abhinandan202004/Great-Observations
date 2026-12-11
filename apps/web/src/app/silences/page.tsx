"use client";

import { type FormEvent, useEffect, useId, useRef, useState } from "react";
import { formatTime, getJson, postJson } from "@/lib/api";
import { useUserInvalid } from "@/lib/user-invalid";

type Silence = {
  id: string;
  service: string;
  rule_id: string | null;
  rule: string | null;
  match: Record<string, string>;
  starts_at: string;
  ends_at: string;
  reason: string;
  created_by: string;
  created_at: string;
  muted: number;
};
type Rule = { id: string; name: string; service: string };

const HOURS = [1, 2, 4, 8, 24];

/** Active, upcoming or ended, in words, against the time the list was loaded. */
function state(silence: Silence, now: number): string {
  const starts = Date.parse(silence.starts_at);
  const ends = Date.parse(silence.ends_at);
  if (ends <= now) return `Ended ${formatTime(silence.ends_at)}`;
  if (starts > now) return `Starts ${formatTime(silence.starts_at)}`;
  const minutes = Math.ceil((ends - now) / 60_000);
  const left = minutes < 120 ? `${minutes} min` : `${Math.round(minutes / 60)} h`;
  return `Active, ${left} left`;
}

function scope(silence: Silence): string {
  const labels = Object.entries(silence.match).map(([key, value]) => `${key}=${value}`);
  return [silence.rule ?? "every rule", ...labels].join(", ");
}

export default function SilencesPage() {
  const id = useId();
  const form = useRef<HTMLFormElement>(null);
  const [silences, setSilences] = useState<Silence[] | null>(null);
  const [loadedAt, setLoadedAt] = useState(0);
  const [services, setServices] = useState<string[]>([]);
  const [rules, setRules] = useState<Rule[]>([]);
  const [service, setService] = useState("");
  const [message, setMessage] = useState("");
  useUserInvalid(form);

  const load = () =>
    getJson<Silence[]>("/silences")
      .then((list) => {
        setSilences(list);
        setLoadedAt(Date.now());
      })
      .catch((reason) => setMessage(String(reason)));

  useEffect(() => {
    load();
    getJson<string[]>("/services")
      .then(setServices)
      .catch((reason) => setMessage(String(reason)));
    getJson<Rule[]>("/alert-rules")
      .then(setRules)
      .catch(() => setRules([])); // without the list, a silence covers every rule
  }, []);

  async function act(work: () => Promise<string>) {
    try {
      setMessage(await work());
      await load();
    } catch (reason) {
      setMessage(String(reason));
    }
  }

  async function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const target = event.currentTarget;
    const data = new FormData(target);
    const hours = Number(data.get("hours"));
    const match = String(data.get("match") ?? "")
      .split(/[\s,]+/)
      .filter(Boolean);
    await act(async () => {
      await postJson("/silences", {
        service,
        rule_id: data.get("rule_id") || null,
        match,
        ends_at: new Date(Date.now() + hours * 3_600_000).toISOString(),
        reason: String(data.get("reason")).trim(),
      });
      target.reset();
      setService("");
      return `Silenced ${service} for ${hours} h.`;
    });
  }

  const field = (name: string) => ({
    id: `${id}-${name}`,
    name,
    "data-error": `${id}-${name}-error`,
  });
  const error = (name: string, text: string) => (
    <p id={`${id}-${name}-error`} className="error-msg">
      <span role="img" aria-label="Error" className="error-icon" /> {text}
    </p>
  );

  return (
    <main className="shell wide" data-theme="ops">
      <h1>Silences</h1>
      <p>
        A silence stops a service’s alerts from paging Slack, Teams or webhooks for a while, such
        as during maintenance. The alerts still appear on Drafts, marked silenced.
      </p>
      <p role="status">{message}</p>

      <section aria-labelledby={`${id}-list`}>
        <h2 id={`${id}-list`}>Current and recent</h2>
        {silences === null ? null : silences.length === 0 ? (
          <p>No silences in the last 7 days.</p>
        ) : (
          <div className="table-wrapper" role="region" aria-labelledby={`${id}-list`} tabIndex={0}>
            <table>
              <thead>
                <tr>
                  <th scope="col">Service</th>
                  <th scope="col">Covers</th>
                  <th scope="col">When</th>
                  <th scope="col">Reason</th>
                  <th scope="col">Alerts muted</th>
                  <th scope="col">Actions</th>
                </tr>
              </thead>
              <tbody>
                {silences.map((silence) => {
                  const ended = Date.parse(silence.ends_at) <= loadedAt;
                  return (
                    <tr key={silence.id}>
                      <th scope="row">{silence.service}</th>
                      <td>{scope(silence)}</td>
                      <td>{state(silence, loadedAt)}</td>
                      <td>
                        {silence.reason}
                        <br />
                        <small>by {silence.created_by}</small>
                      </td>
                      <td>{silence.muted}</td>
                      <td>
                        {!ended && (
                          <button
                            type="button"
                            aria-label={`End the silence on ${silence.service} now`}
                            onClick={() =>
                              act(async () => {
                                await postJson(`/silences/${silence.id}/expire`, {});
                                return `Ended the silence on ${silence.service}.`;
                              })
                            }
                          >
                            End now
                          </button>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section aria-labelledby={`${id}-add`}>
        <h2 id={`${id}-add`}>Silence a service</h2>
        <form ref={form} className="stack" onSubmit={add} aria-labelledby={`${id}-add`}>
          <div className="field">
            <label htmlFor={`${id}-service`}>Service</label>
            <select
              {...field("service")}
              required
              value={service}
              onChange={(event) => setService(event.target.value)}
            >
              <option value="" disabled>
                Choose a service
              </option>
              {services.map((name) => (
                <option key={name}>{name}</option>
              ))}
            </select>
            {error("service", "Choose the service to silence.")}
          </div>
          <div className="field">
            <label htmlFor={`${id}-rule_id`}>Rule</label>
            <select {...field("rule_id")} defaultValue="" key={service}>
              <option value="">Every rule</option>
              {rules
                .filter((rule) => rule.service === service)
                .map((rule) => (
                  <option key={rule.id} value={rule.id}>
                    {rule.name}
                  </option>
                ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor={`${id}-match`}>Only series with these labels (optional)</label>
            <span id={`${id}-match-hint`} className="status">
              key=value, separated by spaces, such as host.name=web-1
            </span>
            <input
              {...field("match")}
              aria-describedby={`${id}-match-hint`}
              pattern="\s*([^=\s,]+=[^\s,]*[\s,]*)*"
              autoComplete="off"
              spellCheck={false}
            />
            {error("match", "Write each label as key=value.")}
          </div>
          <fieldset>
            <legend>For</legend>
            <div className="filters">
              {HOURS.map((hours) => (
                <label key={hours} className="check">
                  <input type="radio" name="hours" value={hours} defaultChecked={hours === 1} />
                  {hours} h
                </label>
              ))}
            </div>
          </fieldset>
          <div className="field">
            <label htmlFor={`${id}-reason`}>Reason</label>
            <input {...field("reason")} required maxLength={500} placeholder="Database upgrade" />
            {error("reason", "Say why, so others know.")}
          </div>
          <button type="submit">Silence</button>
        </form>
      </section>
    </main>
  );
}
