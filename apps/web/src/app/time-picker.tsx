"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useCallback, useEffect, useId, useState } from "react";
import {
  namedRange,
  RANGES,
  readWindow,
  REFRESHES,
  refreshMs,
  resolve,
  toLocalInput,
  type Window,
} from "@/lib/timerange";

type Changes = Record<string, string | string[] | null>;

/** The page's query string, and a way to change some of it without a new history entry. */
export function useSearch() {
  const params = useSearchParams();
  const router = useRouter();
  const path = usePathname();
  const update = useCallback(
    (changes: Changes) => {
      const next = new URLSearchParams(params.toString());
      for (const [key, value] of Object.entries(changes)) {
        next.delete(key);
        if (value !== null)
          for (const one of [value].flat()) next.append(key, one);
      }
      router.replace(`${path}?${next}`, { scroll: false });
    },
    [params, path, router],
  );
  return [params, update] as const;
}

/** The window in the URL, and a counter that ticks at its refresh interval. */
export function useWindow(params: URLSearchParams): [Window, number] {
  // Only judges whether an absolute window is valid, so the moment the page opened will do.
  const [opened] = useState(Date.now);
  const window = readWindow(params, opened);
  const [tick, setTick] = useState(0);
  const every = refreshMs(window.refresh);
  useEffect(() => {
    if (every === null) return;
    const timer = setInterval(() => setTick((n) => n + 1), every);
    return () => clearInterval(timer);
  }, [every]);
  return [window, tick];
}

/** The window as the API's ``from`` and ``to``, resolved now. */
export function bounds(window: Window): { from: string; to: string } {
  const now = Date.now();
  return {
    from: resolve(window.from, now)!.toISOString(),
    to: resolve(window.to, now)!.toISOString(),
  };
}

type PickerProps = { window: Window; update: (c: Changes) => void };

/** A named range or a custom one, and how often to refresh; all of it lives in the URL. */
export function TimePicker(props: PickerProps) {
  // A zoom or a pasted link changes the window from outside: start the form afresh from it.
  return (
    <RangeForm key={`${props.window.from}|${props.window.to}`} {...props} />
  );
}

function RangeForm({ window, update }: PickerProps) {
  const id = useId();
  const named = namedRange(window);
  const [custom, setCustom] = useState(named === null);
  const [start, setStart] = useState(() =>
    toLocalInput(resolve(window.from, Date.now())!),
  );
  const [end, setEnd] = useState(() =>
    toLocalInput(resolve(window.to, Date.now())!),
  );
  const [error, setError] = useState("");

  function apply(event: React.FormEvent) {
    event.preventDefault();
    const from = new Date(start);
    const to = new Date(end);
    if (
      Number.isNaN(from.getTime()) ||
      Number.isNaN(to.getTime()) ||
      from >= to
    ) {
      setError("The range must start before it ends.");
      return;
    }
    setError("");
    update({ from: from.toISOString(), to: to.toISOString() });
  }

  return (
    <form
      className="filters time-picker"
      onSubmit={apply}
      aria-label="Time range"
    >
      <label>
        Time range
        <select
          value={custom ? "custom" : (named ?? "custom")}
          onChange={(event) => {
            if (event.target.value === "custom") {
              setCustom(true);
            } else {
              setCustom(false);
              update({ from: event.target.value, to: null });
            }
          }}
        >
          {RANGES.map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
          <option value="custom">Custom range</option>
        </select>
      </label>
      {custom && (
        <>
          <label>
            From
            <input
              type="datetime-local"
              value={start}
              onChange={(e) => setStart(e.target.value)}
              aria-describedby={error ? `${id}-error` : undefined}
              required
            />
          </label>
          <label>
            To
            <input
              type="datetime-local"
              value={end}
              onChange={(e) => setEnd(e.target.value)}
              aria-describedby={error ? `${id}-error` : undefined}
              required
            />
          </label>
          <button type="submit">Apply</button>
        </>
      )}
      <label>
        Refresh
        <select
          value={window.refresh}
          onChange={(e) =>
            update({
              refresh: e.target.value === "off" ? null : e.target.value,
            })
          }
        >
          {REFRESHES.map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </label>
      {error && (
        <p id={`${id}-error`} role="alert">
          {error}
        </p>
      )}
    </form>
  );
}
