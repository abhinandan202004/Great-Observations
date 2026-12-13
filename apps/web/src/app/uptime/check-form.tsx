"use client";

import { type FormEvent, useId, useRef, useState } from "react";
import { useUserInvalid } from "@/lib/user-invalid";

export type Check = {
  id: string;
  name: string;
  service: string;
  url: string;
  expected_status: string;
  body_contains: string | null;
  interval_seconds: number;
  timeout_seconds: number;
  enabled: boolean;
  last_checked_at: string | null;
  last_up: boolean | null;
  last_status: number | null;
  last_ms: number | null;
  last_error: string | null;
  uptime_24h: number | null;
  uptime_7d: number | null;
};
export type CheckBody = Pick<
  Check,
  | "name"
  | "service"
  | "url"
  | "expected_status"
  | "body_contains"
  | "interval_seconds"
  | "timeout_seconds"
  | "enabled"
>;

const INTERVALS: [number, string][] = [
  [30, "30 s"],
  [60, "1 min"],
  [300, "5 min"],
];

/** Make or change one uptime check. */
export function CheckForm(props: {
  check: Check | null;
  services: string[];
  onSave: (body: CheckBody) => Promise<void>;
  onCancel: () => void;
}) {
  const { check } = props;
  const id = useId();
  const form = useRef<HTMLFormElement>(null);
  const [problem, setProblem] = useState("");
  const [saving, setSaving] = useState(false);
  useUserInvalid(form);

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

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (saving) return; // one save at a time
    const data = new FormData(event.currentTarget);
    const body: CheckBody = {
      name: String(data.get("name")).trim(),
      service: String(data.get("service")),
      url: String(data.get("url")).trim(),
      expected_status: String(data.get("expected_status")).trim().toLowerCase(),
      body_contains: String(data.get("body_contains") ?? "").trim() || null,
      interval_seconds: Number(data.get("interval_seconds")),
      timeout_seconds: Number(data.get("timeout_seconds")),
      enabled: data.get("enabled") === "on",
    };
    setSaving(true);
    setProblem("");
    try {
      await props.onSave(body);
    } catch (reason) {
      setProblem(String(reason));
    } finally {
      setSaving(false);
    }
  }

  return (
    <form ref={form} className="stack rule-form" onSubmit={submit} aria-labelledby={`${id}-title`}>
      <h1 id={`${id}-title`}>{check ? `Edit ${check.name}` : "New uptime check"}</h1>

      <div className="field">
        <label htmlFor={`${id}-name`}>Name</label>
        <input {...field("name")} required maxLength={120} defaultValue={check?.name} />
        {error("name", "Name the check.")}
      </div>

      <div className="field">
        <label htmlFor={`${id}-service`}>Service</label>
        <select {...field("service")} required defaultValue={check?.service ?? ""}>
          <option value="" disabled>
            Choose a service
          </option>
          {props.services.map((name) => (
            <option key={name}>{name}</option>
          ))}
        </select>
        {error("service", "Choose the service it belongs to; its team is paged.")}
      </div>

      <div className="field">
        <label htmlFor={`${id}-url`}>URL</label>
        <span id={`${id}-url-hint`} className="status">
          Internal addresses such as http://api:8000/health are fine.
        </span>
        <input
          {...field("url")}
          type="url"
          required
          maxLength={2000}
          defaultValue={check?.url}
          aria-describedby={`${id}-url-hint`}
          autoComplete="off"
          spellCheck={false}
        />
        {error("url", "Enter a URL starting with http:// or https://.")}
      </div>

      <div className="field">
        <label htmlFor={`${id}-expected_status`}>Expected status</label>
        <span id={`${id}-expected_status-hint`} className="status">
          2xx, 3xx, or one code such as 204. Redirects are not followed.
        </span>
        <input
          {...field("expected_status")}
          required
          pattern="[23][xX][xX]|[1-5][0-9][0-9]"
          defaultValue={check?.expected_status ?? "2xx"}
          aria-describedby={`${id}-expected_status-hint`}
          autoComplete="off"
          spellCheck={false}
        />
        {error("expected_status", "Enter 2xx, 3xx or a three-digit code.")}
      </div>

      <div className="field">
        <label htmlFor={`${id}-body_contains`}>Body must contain (optional)</label>
        <input
          {...field("body_contains")}
          maxLength={200}
          defaultValue={check?.body_contains ?? ""}
          autoComplete="off"
        />
      </div>

      <fieldset>
        <legend>Check every</legend>
        {INTERVALS.map(([seconds, label]) => (
          <div key={seconds} className="choice">
            <input
              type="radio"
              id={`${id}-interval-${seconds}`}
              name="interval_seconds"
              value={seconds}
              defaultChecked={(check?.interval_seconds ?? 60) === seconds}
            />
            <label htmlFor={`${id}-interval-${seconds}`}>{label}</label>
          </div>
        ))}
      </fieldset>

      <div className="field">
        <label htmlFor={`${id}-timeout_seconds`}>Timeout (seconds)</label>
        <input
          {...field("timeout_seconds")}
          type="number"
          required
          min={1}
          max={30}
          step={1}
          inputMode="numeric"
          defaultValue={check?.timeout_seconds ?? 10}
        />
        {error("timeout_seconds", "Enter whole seconds, from 1 to 30.")}
      </div>

      <div className="choice">
        <input
          type="checkbox"
          id={`${id}-enabled`}
          name="enabled"
          defaultChecked={check?.enabled ?? true}
        />
        <label htmlFor={`${id}-enabled`}>Enabled</label>
      </div>

      <p role="status">{problem}</p>
      <div className="actions">
        <button type="button" onClick={props.onCancel}>
          Cancel
        </button>
        <button type="submit" aria-disabled={saving || undefined}>
          {check ? "Save changes" : "Create check"}
        </button>
      </div>
    </form>
  );
}
