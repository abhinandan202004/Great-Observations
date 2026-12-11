import { Suspense } from "react";
import { TraceSearch } from "./search";

// The search and the time range live in the URL, read on the client inside a Suspense boundary.
export default function TracesPage() {
  return (
    <Suspense
      fallback={
        <main className="shell wide status" data-theme="ops">
          Loading…
        </main>
      }
    >
      <TraceSearch />
    </Suspense>
  );
}
