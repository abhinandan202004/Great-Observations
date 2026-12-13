"use client";

import { type FormEvent, useEffect, useId, useRef, useState } from "react";
import { getJson } from "@/lib/api";
import { useUserInvalid } from "@/lib/user-invalid";

export type Kind = "threshold" | "anomaly" | "absence" | "log";
export type Rule = {
  id: string;
  name: string;
  service: string;
  metric: string;
  kind: Kind | "slo"; // "slo" rules belong to an SLO and are never edited here
  comparator: "above" | "below" | "either";
  threshold: number | null;
  duration_seconds: number;
  severity: string;
  enabled: boolean;
  auto: boolean;
  log_levels: string[];
  log_query: string | null;
  slo_id?: string | null;
};
export type RuleBody = Omit<Rule, "id" | "auto">;

const KINDS: [Kind, string, string][] = [
  ["threshold", "Threshold", "A metric stays above or below a value for a while."],
  ["anomaly", "Anomaly", "A metric leaves the range it has learned from its own past."],
  ["absence", "Absence", "A series stops reporting, such as a host that is down."],
  ["log", "Log lines", "More matching log lines than allowed within a window."],
];
const LEVELS = ["error", "warning", "info", "debug"];
const SEVERITIES = ["P1", "P2", "P3", "P4"];
const DIRECTIONS = { above: "Above", below: "Below", either: "Either way" };
const METRIC_HISTORY_MS = 24 * 60 * 60 * 1000;

/** Create or edit one rule. Fields show for the chosen kind only; the API clears the rest. */
export function RuleForm(props: {
  rule: Rule | null;
  services: string[];
  onSave: (body: RuleBody) => Promise<void>;
  onCancel: () => void;
}) {
  const { rule } = props;
  const id = useId();
  const form = useRef<HTMLFormElement>(null);
  const [kind, setKind] = useState<Kind>((rule?.kind ?? "threshold") as Kind);
  const [service, setService] = useState(rule?.service ?? "");
  const [metrics, setMetrics] = useState<string[]>([]);
  const [problem, setProblem] = useState("");
  const [saving, setSaving] = useState(false);
  useUserInvalid(form);

  useEffect(() => {
    if (!service) return;
    const since = new Date(Date.now() - METRIC_HISTORY_MS).toISOString();
    getJson<string[]>(
      `/services/${encodeURIComponent(service)}/metrics?since=${encodeURIComponent(since)}`,
    )
      .then(setMetrics)
      .catch(() => setMetrics([])); // the list only helps typing; the name can still be typed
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
    const target = event.currentTarget;
    const data = new FormData(target);
    const levels = data.getAll("log_levels").map(String);
    const query = String(data.get("log_query") ?? "").trim();
    const queryField = target.elements.namedItem("log_query") as HTMLInputElement | null;
    if (kind === "log" && queryField) {
      // One field carries the "a level or some text" rule, so the browser can point at it.
      queryField.setCustomValidity(levels.length || query ? "" : "Choose a level or text.");
      if (!target.reportValidity()) return;
    }
    const minutes = Number(data.get("minutes") ?? 0);
    const body: RuleBody = {
      name: String(data.get("name")),
      service,
      metric: kind === "log" ? "log lines" : String(data.get("metric")),
      kind,
      comparator: (data.get("comparator") as Rule["comparator"]) ?? "either",
      threshold: kind === "threshold" || kind === "log" ? Number(data.get("threshold")) : null,
      duration_seconds: kind === "anomaly" ? (rule?.duration_seconds ?? 0) : minutes * 60,
      severity: String(data.get("severity")),
      enabled: data.get("enabled") === "on",
      log_levels: kind === "log" ? levels : [],
      log_query: kind === "log" ? query || null : null,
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

  const minutesLabel = {
    threshold: "For at least (minutes)",
    absence: "Silent for (minutes)",
    log: "Window (minutes)",
    anomaly: "",
  }[kind];
  const directions =
    kind === "threshold" ? (["above", "below"] as const) : (["above", "below", "either"] as const);

  return (
    <form ref={form} className="stack rule-form" onSubmit={submit} aria-labelledby={`${id}-title`}>
      <h1 id={`${id}-title`}>{rule ? `Edit ${rule.name}` : "New alert rule"}</h1>

      <div className="field">
        <label htmlFor={`${id}-name`}>Name</label>
        <input {...field("name")} required maxLength={120} defaultValue={rule?.name} />
        {error("name", "Name the rule.")}
      </div>

      <fieldset>
        <legend>Fires on</legend>
        {KINDS.map(([value, label, hint]) => (
          <div key={value} className="choice">
            <input
              type="radio"
              id={`${id}-kind-${value}`}
              name="kind"
              value={value}
              checked={kind === value}
              // An automatic rule is made by anomaly watching and stays an anomaly rule.
              disabled={rule?.auto && value !== "anomaly"}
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
          {props.services.map((name) => (
            <option key={name}>{name}</option>
          ))}
        </select>
        {error("service", "Choose the service the rule watches.")}
      </div>

      {kind !== "log" && (
        <div className="field">
          <label htmlFor={`${id}-metric`}>Metric</label>
          <input
            {...field("metric")}
            required
            maxLength={200}
            list={`${id}-metrics`}
            defaultValue={rule?.kind === "log" ? "" : rule?.metric}
            autoComplete="off"
            spellCheck={false}
          />
          {/* The error follows the input directly: CSS shows it with :user-invalid + .error-msg. */}
          {error("metric", "Name the metric, such as cpu_percent.")}
          <datalist id={`${id}-metrics`}>
            {metrics.map((name) => (
              <option key={name} value={name} />
            ))}
          </datalist>
        </div>
      )}

      {(kind === "threshold" || kind === "anomaly") && (
        <fieldset>
          <legend>{kind === "threshold" ? "Fires when the value is" : "Fires when unusually"}</legend>
          {directions.map((value) => (
            <div key={value} className="choice">
              <input
                type="radio"
                id={`${id}-comparator-${value}`}
                name="comparator"
                value={value}
                required
                defaultChecked={(rule?.comparator ?? "above") === value}
              />
              <label htmlFor={`${id}-comparator-${value}`}>
                {kind === "anomaly" && value !== "either"
                  ? value === "above"
                    ? "High"
                    : "Low"
                  : DIRECTIONS[value]}
              </label>
            </div>
          ))}
        </fieldset>
      )}

      {kind === "log" && (
        <>
          <fieldset>
            <legend>Levels</legend>
            {LEVELS.map((level) => (
              <div key={level} className="choice">
                <input
                  type="checkbox"
                  id={`${id}-level-${level}`}
                  name="log_levels"
                  value={level}
                  defaultChecked={
                    rule?.kind === "log" ? rule.log_levels.includes(level) : level === "error"
                  }
                />
                <label htmlFor={`${id}-level-${level}`}>{level}</label>
              </div>
            ))}
          </fieldset>
          <div className="field">
            <label htmlFor={`${id}-log_query`}>Text to match (optional)</label>
            <span id={`${id}-log_query-hint`} className="status">
              Words, &quot;a phrase&quot; or -excluded, as in the logs explorer.
            </span>
            <input
              {...field("log_query")}
              maxLength={200}
              defaultValue={rule?.log_query ?? ""}
              aria-describedby={`${id}-log_query-hint`}
              onInput={(event) => event.currentTarget.setCustomValidity("")}
              autoComplete="off"
            />
            {error("log_query", "Choose at least one level, or enter text to match.")}
          </div>
        </>
      )}

      {(kind === "threshold" || kind === "log") && (
        <div className="field">
          <label htmlFor={`${id}-threshold`}>
            {kind === "log" ? "Lines allowed in the window" : "Threshold"}
          </label>
          <input
            {...field("threshold")}
            key={kind} // each kind starts from its own default
            type="number"
            required
            step={kind === "log" ? 1 : "any"}
            min={kind === "log" ? 0 : undefined}
            inputMode={kind === "log" ? "numeric" : "decimal"}
            defaultValue={rule?.kind === kind ? (rule.threshold ?? "") : kind === "log" ? 0 : ""}
          />
          {error(
            "threshold",
            kind === "log" ? "Enter a whole number of lines, 0 or more." : "Enter a number.",
          )}
        </div>
      )}

      {kind !== "anomaly" && (
        <div className="field">
          <label htmlFor={`${id}-minutes`}>{minutesLabel}</label>
          <input
            {...field("minutes")}
            key={kind} // each kind starts from its own default
            type="number"
            required
            step={1}
            min={kind === "threshold" ? 0 : 1}
            max={1440}
            inputMode="numeric"
            defaultValue={
              rule?.kind === kind ? rule.duration_seconds / 60 : kind === "threshold" ? 1 : 5
            }
          />
          {error(
            "minutes",
            kind === "threshold"
              ? "Enter whole minutes, from 0 to 1440."
              : "Enter whole minutes, from 1 to 1440.",
          )}
        </div>
      )}

      <fieldset>
        <legend>Severity</legend>
        {SEVERITIES.map((severity) => (
          <div key={severity} className="choice">
            <input
              type="radio"
              id={`${id}-severity-${severity}`}
              name="severity"
              value={severity}
              defaultChecked={(rule?.severity ?? "P3") === severity}
            />
            <label htmlFor={`${id}-severity-${severity}`}>{severity}</label>
          </div>
        ))}
      </fieldset>

      <div className="choice">
        <input
          type="checkbox"
          id={`${id}-enabled`}
          name="enabled"
          defaultChecked={rule?.enabled ?? true}
        />
        <label htmlFor={`${id}-enabled`}>Enabled</label>
      </div>

      <p role="status">{problem}</p>
      <div className="actions">
        <button type="button" onClick={props.onCancel}>
          Cancel
        </button>
        <button type="submit" aria-disabled={saving || undefined}>
          {rule ? "Save changes" : "Create rule"}
        </button>
      </div>
    </form>
  );
}
