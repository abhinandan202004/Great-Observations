"use client";

import { type FormEvent, useEffect, useId, useRef, useState } from "react";
import { getJson } from "@/lib/api";
import { SEVERITIES } from "@/lib/incidents";
import { useUserInvalid } from "@/lib/user-invalid";
import type { Point } from "../chart";

export type SloKind = "availability" | "latency" | "uptime";
export type Slo = {
  id: string;
  name: string;
  service: string;
  kind: SloKind;
  operation: string | null;
  latency_ms: number | null;
  check_id: string | null;
  check: string | null;
  target: number;
  window_days: 7 | 28 | 30;
  alert: boolean;
  severity: string;
  rule_id: string | null;
  objective: string;
  events: number;
  attainment: number | null;
  budget_left: number;
  burn_1h: number;
  state: string;
};
export type SloDetail = Slo & { attainment_hourly: Point[]; budget_hourly: Point[] };
export type SloBody = Pick<
  Slo,
  | "name"
  | "service"
  | "kind"
  | "operation"
  | "latency_ms"
  | "check_id"
  | "target"
  | "window_days"
  | "alert"
  | "severity"
>;
export type CheckChoice = { id: string; name: string; service: string };

const KINDS: [SloKind, string, string][] = [
  ["availability", "Availability", "Requests that did not fail, from traces."],
  ["latency", "Latency", "Requests answered within a time limit, from traces."],
  ["uptime", "Uptime", "Probes of an uptime check that succeeded."],
];
const WINDOWS = [7, 28, 30] as const;

/** Make or change one SLO; the fields shown follow its kind. */
export function SloForm(props: {
  slo: Slo | null;
  services: string[];
  checks: CheckChoice[];
  onSave: (body: SloBody) => Promise<void>;
  onCancel: () => void;
}) {
  const { slo } = props;
  const id = useId();
  const form = useRef<HTMLFormElement>(null);
  const [kind, setKind] = useState<SloKind>(slo?.kind ?? "availability");
  const [service, setService] = useState(slo?.service ?? "");
  const [operations, setOperations] = useState<string[]>([]);
  const [problem, setProblem] = useState("");
  const [saving, setSaving] = useState(false);
  useUserInvalid(form);

  useEffect(() => {
    if (!service) return;
    // The service's operations seen in the last day, to pick from; any name may be typed.
    const since = new Date(Date.now() - 86_400_000).toISOString();
    getJson<{ operations: { name: string }[] }>(
      `/apm/services/${encodeURIComponent(service)}?${new URLSearchParams({ since })}`,
    )
      .then((detail) => setOperations(detail.operations.map((op) => op.name)))
      .catch(() => setOperations([]));
  }, [service]);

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
    const body: SloBody = {
      name: String(data.get("name")).trim(),
      service,
      kind,
      operation: kind === "uptime" ? null : String(data.get("operation") ?? "").trim() || null,
      latency_ms: kind === "latency" ? Number(data.get("latency_ms")) : null,
      check_id: kind === "uptime" ? String(data.get("check_id")) : null,
      target: Number(data.get("target")),
      window_days: Number(data.get("window_days")) as SloBody["window_days"],
      alert: data.get("alert") === "on",
      severity: String(data.get("severity")),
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

  const checks = props.checks.filter((check) => check.service === service);
  return (
    <form ref={form} className="stack rule-form" onSubmit={submit} aria-labelledby={`${id}-title`}>
      <h1 id={`${id}-title`}>{slo ? `Edit ${slo.name}` : "New SLO"}</h1>

      <div className="field">
        <label htmlFor={`${id}-name`}>Name</label>
        <input {...field("name")} required maxLength={120} defaultValue={slo?.name} />
        {error("name", "Name the SLO.")}
      </div>

      <div className="field">
        <label htmlFor={`${id}-service`}>Service</label>
        <select
          {...field("service")}
          required
          value={service}
          onChange={(e) => setService(e.target.value)}
        >
          <option value="" disabled>
            Choose a service
          </option>
          {props.services.map((name) => (
            <option key={name}>{name}</option>
          ))}
        </select>
        {error("service", "Choose the service it promises for; its team is paged.")}
      </div>

      <fieldset>
        <legend>What counts as good</legend>
        {KINDS.map(([value, label, hint]) => (
          <div key={value} className="choice">
            <input
              type="radio"
              id={`${id}-kind-${value}`}
              name="kind"
              value={value}
              checked={kind === value}
              onChange={() => setKind(value)}
              aria-describedby={`${id}-kind-${value}-hint`}
            />
            <label htmlFor={`${id}-kind-${value}`}>{label}</label>
            <span id={`${id}-kind-${value}-hint`} className="status">
              {hint}
            </span>
          </div>
        ))}
      </fieldset>

      {kind !== "uptime" && (
        <div className="field">
          <label htmlFor={`${id}-operation`}>Operation (optional)</label>
          <span id={`${id}-operation-hint`} className="status">
            Leave empty to count every request the service answers.
          </span>
          <input
            {...field("operation")}
            list={`${id}-operations`}
            maxLength={200}
            defaultValue={slo?.operation ?? ""}
            aria-describedby={`${id}-operation-hint`}
            autoComplete="off"
            spellCheck={false}
          />
          <datalist id={`${id}-operations`}>
            {operations.map((name) => (
              <option key={name} value={name} />
            ))}
          </datalist>
        </div>
      )}

      {kind === "latency" && (
        <div className="field">
          <label htmlFor={`${id}-latency_ms`}>Answered within (ms)</label>
          <input
            {...field("latency_ms")}
            type="number"
            required
            min={1}
            max={600000}
            step={1}
            inputMode="numeric"
            defaultValue={slo?.latency_ms ?? 500}
          />
          {error("latency_ms", "Enter whole milliseconds, from 1 to 600000.")}
        </div>
      )}

      {kind === "uptime" && (
        <div className="field">
          <label htmlFor={`${id}-check_id`}>Uptime check</label>
          <select {...field("check_id")} required defaultValue={slo?.check_id ?? ""}>
            <option value="" disabled>
              {checks.length ? "Choose a check" : "This service has no uptime checks"}
            </option>
            {checks.map((check) => (
              <option key={check.id} value={check.id}>
                {check.name}
              </option>
            ))}
          </select>
          {error("check_id", "Choose one of this service's uptime checks.")}
        </div>
      )}

      <div className="field">
        <label htmlFor={`${id}-target`}>Target (% good)</label>
        <span id={`${id}-target-hint`} className="status">
          99.9 leaves 0.1% of events as the error budget.
        </span>
        <input
          {...field("target")}
          type="number"
          required
          min={50}
          max={99.999}
          step="any"
          inputMode="decimal"
          defaultValue={slo?.target ?? 99.5}
          aria-describedby={`${id}-target-hint`}
        />
        {error("target", "Enter a percentage from 50 up to, but not including, 100.")}
      </div>

      <fieldset>
        <legend>Over the last</legend>
        {WINDOWS.map((days) => (
          <div key={days} className="choice">
            <input
              type="radio"
              id={`${id}-window-${days}`}
              name="window_days"
              value={days}
              defaultChecked={(slo?.window_days ?? 28) === days}
            />
            <label htmlFor={`${id}-window-${days}`}>{days} days</label>
          </div>
        ))}
      </fieldset>

      <div className="choice">
        <input type="checkbox" id={`${id}-alert`} name="alert" defaultChecked={slo?.alert ?? true} />
        <label htmlFor={`${id}-alert`}>Alert when the budget burns too fast</label>
      </div>

      <fieldset>
        <legend>Severity of its alerts</legend>
        {SEVERITIES.map((severity) => (
          <div key={severity} className="choice">
            <input
              type="radio"
              id={`${id}-severity-${severity}`}
              name="severity"
              value={severity}
              defaultChecked={(slo?.severity ?? "P2") === severity}
            />
            <label htmlFor={`${id}-severity-${severity}`}>{severity}</label>
          </div>
        ))}
      </fieldset>

      <p role="status">{problem}</p>
      <div className="actions">
        <button type="button" onClick={props.onCancel}>
          Cancel
        </button>
        <button type="submit" aria-disabled={saving || undefined}>
          {slo ? "Save changes" : "Create SLO"}
        </button>
      </div>
    </form>
  );
}
