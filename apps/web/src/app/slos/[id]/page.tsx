import { Suspense } from "react";
import { SloView } from "./slo";

// The SLO id comes from the route, read on the client inside a Suspense boundary.
export default function SloPage() {
  return (
    <Suspense
      fallback={
        <main className="shell wide status" data-theme="ops">
          Loading…
        </main>
      }
    >
      <SloView />
    </Suspense>
  );
}
