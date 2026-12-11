import { Suspense } from "react";
import { ServiceMapView } from "./service-map";

// The time range lives in the URL, read on the client inside a Suspense boundary.
export default function ServiceMapPage() {
  return (
    <Suspense
      fallback={
        <main className="shell wide status" data-theme="ops">
          Loading…
        </main>
      }
    >
      <ServiceMapView />
    </Suspense>
  );
}
