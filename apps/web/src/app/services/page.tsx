import { Suspense } from "react";
import { ServicesView } from "./services";

// The time range lives in the URL, read on the client inside a Suspense boundary.
export default function ServicesPage() {
  return (
    <Suspense
      fallback={
        <main className="shell wide status" data-theme="ops">
          Loading…
        </main>
      }
    >
      <ServicesView />
    </Suspense>
  );
}
