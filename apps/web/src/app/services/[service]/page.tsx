import { Suspense } from "react";
import { ServiceView } from "./service";

// The service and the time range live in the URL, read on the client inside a Suspense boundary.
export default function ServicePage() {
  return (
    <Suspense
      fallback={
        <main className="shell wide status" data-theme="ops">
          Loading…
        </main>
      }
    >
      <ServiceView />
    </Suspense>
  );
}
