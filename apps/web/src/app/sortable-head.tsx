"use client";

import type { Sort } from "@/lib/sort";

/** Column headers whose buttons sort the table, the state in aria-sort (sortable-table). */
export function SortableHead(props: {
  columns: [key: string, label: string][];
  sort: Sort;
  onSort: (key: string, label: string) => void;
}) {
  const { sort } = props;
  return (
    <thead>
      <tr>
        {props.columns.map(([key, label]) => (
          <th
            key={key}
            scope="col"
            aria-sort={sort.key === key ? (sort.ascending ? "ascending" : "descending") : undefined}
          >
            <button
              type="button"
              className="sort"
              {...{ "aria-description": "Sortable" }}
              onClick={() => props.onSort(key, label)}
            >
              {label}
              <span className="sort-icon" aria-hidden="true" />
            </button>
          </th>
        ))}
      </tr>
    </thead>
  );
}
