import { Suspense } from "react";
import { LogsExplorer } from "./explorer";

// The search and the time range live in the URL, read on the client inside a Suspense boundary.
export default function LogsPage() {
  return (
    <Suspense
      fallback={
        <main className="shell wide status" data-theme="ops">
          Loading…
        </main>
      }
    >
      <LogsExplorer />
    </Suspense>
  );
}
