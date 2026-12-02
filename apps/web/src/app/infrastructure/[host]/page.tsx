import { Suspense } from "react";
import { Host } from "./host";

// The host name is only known at request time, so the client view waits inside a Suspense boundary.
export default function HostPage() {
  return (
    <Suspense
      fallback={
        <main className="shell wide status" data-theme="ops">
          Loading…
        </main>
      }
    >
      <Host />
    </Suspense>
  );
}
