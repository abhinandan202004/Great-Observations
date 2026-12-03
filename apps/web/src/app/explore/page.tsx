import { Suspense } from "react";
import { Explorer } from "./explorer";

// The queries and the time range live in the URL, read on the client inside a Suspense boundary.
export default function ExplorePage() {
  return (
    <Suspense
      fallback={
        <main className="shell wide status" data-theme="ops">
          Loading…
        </main>
      }
    >
      <Explorer />
    </Suspense>
  );
}
