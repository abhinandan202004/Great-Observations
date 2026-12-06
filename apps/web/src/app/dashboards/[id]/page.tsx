import { Suspense } from "react";
import { DashboardView } from "./dashboard";

// The time range and variables live in the URL, read on the client inside a Suspense boundary.
export default function DashboardPage() {
  return (
    <Suspense
      fallback={
        <main className="shell wide status" data-theme="ops">
          Loading…
        </main>
      }
    >
      <DashboardView />
    </Suspense>
  );
}
