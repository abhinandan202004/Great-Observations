import { Suspense } from "react";
import { TraceView } from "./trace";

// The trace id comes from the route, read on the client inside a Suspense boundary.
export default function TracePage() {
  return (
    <Suspense
      fallback={
        <main className="shell wide status" data-theme="ops">
          Loading…
        </main>
      }
    >
      <TraceView />
    </Suspense>
  );
}
