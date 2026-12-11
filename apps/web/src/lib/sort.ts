const names = new Intl.Collator(undefined, { numeric: true, sensitivity: "base" });

export type Sort = { key: string; ascending: boolean };

/** Rows sorted by one value: numbers by size, text in natural order; ties keep their order. */
export function sortRows<T>(
  rows: T[],
  value: (row: T) => number | string,
  ascending: boolean,
): T[] {
  const factor = ascending ? 1 : -1;
  return [...rows].sort((a, b) => {
    const [x, y] = [value(a), value(b)];
    return factor * (typeof x === "number" && typeof y === "number" ? x - y : names.compare(String(x), String(y)));
  });
}

/** The next sort after pressing a column: its other direction, or ascending on a new one. */
export const next = (sort: Sort, key: string): Sort => ({
  key,
  ascending: sort.key === key ? !sort.ascending : true,
});
