import type { Point } from "@/app/chart";
import { formatValue, type Query } from "@/lib/explore";

export type Listed = { query: Query; name: string; points: Point[] };

/** Each series' latest, lowest and highest value, in its query's unit. */
export function ValuesTable({ caption, rows }: { caption: string; rows: Listed[] }) {
  return (
    <div className="table-wrapper" role="region" aria-label={caption} tabIndex={0}>
      <table>
        <caption>{caption}</caption>
        <thead>
          <tr>
            <th scope="col">Series</th>
            <th scope="col">Latest</th>
            <th scope="col">Lowest</th>
            <th scope="col">Highest</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((series, index) => {
            const values = series.points.map((p) => p.value);
            const value = (v: number | undefined) => formatValue(series.query, v);
            return (
              <tr key={index}>
                <th scope="row">{series.name}</th>
                <td>{value(values.at(-1))}</td>
                <td>{value(values.length ? Math.min(...values) : undefined)}</td>
                <td>{value(values.length ? Math.max(...values) : undefined)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
