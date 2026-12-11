"use client";

import Link from "next/link";
import { useId, useState } from "react";
import type { LogLine } from "@/lib/logs";

/** One line, and below it the row its time button discloses: the whole message, its ids and
 * every attribute. The message is cut to one line, so the detail row is where it shows whole. */
export function LogRow(props: { line: LogLine; onTrace?: (traceId: string) => void }) {
  const { line } = props;
  const id = useId();
  const [open, setOpen] = useState(false);
  const attrs = Object.entries(line.attrs ?? {});
  return (
    <>
      <tr>
        <th scope="row">
          <button
            type="button"
            className="disclose"
            aria-expanded={open}
            aria-controls={id}
            onClick={() => setOpen(!open)}
          >
            <time dateTime={line.time}>{new Date(line.time).toLocaleString()}</time>
          </button>
        </th>
        <td data-level={line.level}>{line.level}</td>
        <td>{line.service}</td>
        <td className="log-message">{line.message}</td>
      </tr>
      <tr id={id} className="log-detail" hidden={!open}>
        <td colSpan={4}>
          <p className="log-full">{line.message}</p>
          <dl>
            {line.correlation_id && (
              <div>
                <dt>Correlation ID</dt>
                <dd>
                  <code>{line.correlation_id}</code>
                </dd>
              </div>
            )}
            {line.trace_id && (
              <div>
                <dt>Trace ID</dt>
                <dd>
                  <Link href={`/traces/${line.trace_id}`}>
                    <code>{line.trace_id}</code>
                  </Link>{" "}
                  {props.onTrace && (
                    <button type="button" onClick={() => props.onTrace!(line.trace_id!)}>
                      Show this trace’s logs
                    </button>
                  )}
                </dd>
              </div>
            )}
            {line.span_id && (
              <div>
                <dt>Span ID</dt>
                <dd>
                  <code>{line.span_id}</code>
                </dd>
              </div>
            )}
            {attrs.map(([key, value]) => (
              <div key={key}>
                <dt>{key}</dt>
                <dd>{String(value)}</dd>
              </div>
            ))}
          </dl>
        </td>
      </tr>
    </>
  );
}
