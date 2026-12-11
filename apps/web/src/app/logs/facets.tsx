"use client";

import { useId } from "react";
import { type Count, FACET_SAMPLE, type Facets, type Filter } from "@/lib/logs";

type Props = {
  facets: Facets;
  active: (filter: Filter, value: string) => boolean;
  toggle: (filter: Filter, value: string) => void;
};

/** The commonest values among the matching lines; pressing one filters on it. */
export function FacetList(props: Props) {
  const id = useId();
  const { facets } = props;
  return (
    <aside className="facets" aria-labelledby={id}>
      <h2 id={id}>Filter by</h2>
      {facets.sampled >= FACET_SAMPLE && (
        <p className="status">Counted from the newest 10,000 lines.</p>
      )}
      <Group title="Level" filter="level" counts={facets.level} open {...props} />
      <Group title="Service" filter="service" counts={facets.service} open {...props} />
      {Object.entries(facets.attrs).map(([key, counts]) => (
        <Group
          key={key}
          title={key}
          filter="match"
          counts={counts.map((c) => ({ ...c, value: `${key}=${c.value}`, shown: c.value }))}
          {...props}
        />
      ))}
    </aside>
  );
}

function Group(
  props: Props & {
    title: string;
    filter: Filter;
    counts: (Count & { shown?: string })[];
    open?: boolean;
  },
) {
  const { filter, counts } = props;
  return (
    <details open={props.open}>
      <summary>{props.title}</summary>
      <ul>
        {counts.map((c) => (
          <li key={c.value}>
            <button
              type="button"
              aria-pressed={props.active(filter, c.value)}
              onClick={() => props.toggle(filter, c.value)}
            >
              <span className="facet-value">{c.shown ?? c.value}</span>
              <span className="facet-count">{c.count.toLocaleString()}</span>
            </button>
          </li>
        ))}
      </ul>
    </details>
  );
}
