"use client";

import Link from "next/link";
import { useId, useState } from "react";
import { SortableHead } from "@/app/sortable-head";
import { apdexWord, type Figures, perSecond } from "@/lib/apm";
import { next, type Sort, sortRows } from "@/lib/sort";
import { ms } from "@/lib/traces";

const COLUMNS: [keyof Figures, string][] = [
  ["name", "Name"],
  ["rate", "Rate"],
  ["error_percent", "Errors"],
  ["p50_ms", "p50"],
  ["p95_ms", "p95"],
  ["p99_ms", "p99"],
  ["apdex", "Apdex"],
];

/** Services or operations with their rate, errors, latency and Apdex, sortable by any column.
 * ``href`` links each name, when given. */
export function FiguresTable(props: {
  caption: string;
  rows: Figures[];
  first: string;
  href?: (name: string) => string;
}) {
  const id = useId();
  const [sort, setSort] = useState<Sort>({ key: "rate", ascending: false });
  const [announcement, setAnnouncement] = useState("");
  const columns: [string, string][] = COLUMNS.map(([key, label]) =>
    key === "name" ? [key, props.first] : [key, label],
  );
  const shown = sortRows(props.rows, (f) => f[sort.key as keyof Figures], sort.ascending);
  return (
    <>
      <p role="status" className="status">
        {announcement}
      </p>
      <div className="table-wrapper" role="region" aria-labelledby={id} tabIndex={0}>
        <table>
          <caption id={id}>{props.caption}</caption>
          <SortableHead
            columns={columns}
            sort={sort}
            onSort={(key, label) => {
              const sorted = next(sort, key);
              setSort(sorted);
              setAnnouncement(`Sorted by ${label}, ${sorted.ascending ? "ascending" : "descending"}.`);
            }}
          />
          <tbody>
            {shown.map((f) => (
              <tr key={f.name}>
                <th scope="row">{props.href ? <Link href={props.href(f.name)}>{f.name}</Link> : f.name}</th>
                <td>{perSecond(f.rate)}</td>
                <td data-level={f.error_percent >= 5 ? "error" : f.error_percent >= 1 ? "warning" : undefined}>
                  {f.error_percent}%
                </td>
                <td>{ms(f.p50_ms)}</td>
                <td>{ms(f.p95_ms)}</td>
                <td>{ms(f.p99_ms)}</td>
                <td>
                  {f.apdex.toFixed(2)} {apdexWord(f.apdex)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
