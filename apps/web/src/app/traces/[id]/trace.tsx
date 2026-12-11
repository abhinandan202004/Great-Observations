"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { type CSSProperties, useEffect, useId, useState } from "react";
import { LogRow } from "@/app/logs/log-row";
import { getJson } from "@/lib/api";
import { ms, type Placed, type Trace, waterfall } from "@/lib/traces";

export function TraceView() {
  const { id } = useParams<{ id: string }>();
  const heading = useId();
  const [trace, setTrace] = useState<Trace | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getJson<Trace>(`/traces/${id}`)
      .then(setTrace)
      .catch((reason) => setError(String(reason)));
  }, [id]);

  if (!trace) {
    return (
      <main className="shell wide" data-theme="ops">
        {error ? <p role="alert">{error}</p> : <p className="status">Loading…</p>}
      </main>
    );
  }

  const placed = waterfall(trace.spans);
  const root = placed[0];
  const length =
    Math.max(...trace.spans.map((s) => Date.parse(s.start) + s.duration_ms)) -
    Math.min(...trace.spans.map((s) => Date.parse(s.start)));
  const services = [...new Set(trace.spans.map((s) => s.service))];
  const failed = trace.spans.filter((s) => s.status === "error").length;

  return (
    <main className="shell wide" data-theme="ops">
      <p>
        <Link href={`/traces?service=${encodeURIComponent(root.service)}`}>
          Traces of {root.service}
        </Link>
      </p>
      <h1>{root.name}</h1>
      <dl className="trace-facts">
        <div>
          <dt>Trace ID</dt>
          <dd>
            <code>{trace.trace_id}</code>
          </dd>
        </div>
        <div>
          <dt>Started</dt>
          <dd>
            <time dateTime={root.start}>{new Date(root.start).toLocaleString()}</time>
          </dd>
        </div>
        <div>
          <dt>Duration</dt>
          <dd>{ms(length)}</dd>
        </div>
        <div>
          <dt>Spans</dt>
          <dd>
            {trace.spans.length}, {failed ? `${failed} with errors` : "none with errors"}
          </dd>
        </div>
        <div>
          <dt>Services</dt>
          <dd>{services.join(", ")}</dd>
        </div>
      </dl>

      <section aria-labelledby={`${heading}-spans`}>
        <h2 id={`${heading}-spans`}>Waterfall</h2>
        <div className="table-wrapper" role="region" aria-labelledby={`${heading}-spans`} tabIndex={0}>
          <table className="waterfall">
            <thead>
              <tr>
                <th scope="col">Span</th>
                <th scope="col">Service</th>
                <th scope="col">Duration</th>
                <th scope="col">Status</th>
                <th scope="col">Timeline</th>
              </tr>
            </thead>
            <tbody>
              {placed.map((span) => (
                <SpanRow key={span.span_id} span={span} />
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby={`${heading}-logs`}>
        <h2 id={`${heading}-logs`}>Logs</h2>
        {trace.logs === null && <p>Your role cannot read logs.</p>}
        {trace.logs?.length === 0 && <p>No log lines name this trace.</p>}
        {trace.logs && trace.logs.length > 0 && (
          <div className="table-wrapper" role="region" aria-labelledby={`${heading}-logs`} tabIndex={0}>
            <table className="log-table">
              <thead>
                <tr>
                  <th scope="col">Time</th>
                  <th scope="col">Level</th>
                  <th scope="col">Service</th>
                  <th scope="col">Message</th>
                </tr>
              </thead>
              <tbody>
                {trace.logs.map((line) => (
                  <LogRow key={line.id} line={line} />
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  );
}

/** One span: its name indented by depth, a bar placed on the trace's timeline, and a row it
 * discloses with its status message, attributes and events. */
function SpanRow({ span }: { span: Placed }) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const bar = { "--offset": span.offset, "--width": span.width } as CSSProperties;
  return (
    <>
      <tr data-status={span.status}>
        <th scope="row" style={{ "--depth": span.depth } as CSSProperties}>
          <button
            type="button"
            className="disclose"
            aria-expanded={open}
            aria-controls={id}
            onClick={() => setOpen(!open)}
          >
            {span.name}
          </button>
        </th>
        <td>{span.service}</td>
        <td>{ms(span.duration_ms)}</td>
        <td data-level={span.status === "error" ? "error" : undefined}>
          {span.status === "error" ? "Error" : "OK"}
        </td>
        <td className="timeline" aria-hidden="true">
          <span className="span-bar" style={bar} />
        </td>
      </tr>
      <tr id={id} className="log-detail" hidden={!open}>
        <td colSpan={5}>
          <dl>
            <div>
              <dt>Kind</dt>
              <dd>{span.kind}</dd>
            </div>
            <div>
              <dt>Span ID</dt>
              <dd>
                <code>{span.span_id}</code>
              </dd>
            </div>
            {span.status_message && (
              <div>
                <dt>Status message</dt>
                <dd>{span.status_message}</dd>
              </div>
            )}
            {Object.entries(span.attrs).map(([key, value]) => (
              <div key={key}>
                <dt>{key}</dt>
                <dd>{String(value)}</dd>
              </div>
            ))}
            {span.events.map((event, index) => (
              <div key={index}>
                <dt>Event at {new Date(event.time).toLocaleTimeString()}</dt>
                <dd>
                  {event.name}
                  {Object.keys(event.attrs).length > 0 && ` ${JSON.stringify(event.attrs)}`}
                </dd>
              </div>
            ))}
          </dl>
        </td>
      </tr>
    </>
  );
}
