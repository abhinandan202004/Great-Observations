import Image from "next/image";
import Link from "next/link";
import racks from "@/assets/server-racks.webp";

const TICKETING = [
  ["/incidents", "Incidents", "Every open incident, its status and SLA clock."],
  [
    "/incidents/new",
    "Raise an incident",
    "Raise one by hand when no alert caught it.",
  ],
  ["/oncall", "On-call", "Who is on shift now, and the rotation."],
  ["/runbooks", "Runbooks", "Search what fixed it last time."],
  ["/admin/ai", "AI suggestions", "Ranked root causes, and how often they were right."],
] as const;

const OBSERVABILITY = [
  ["/infrastructure", "Infrastructure", "Every server's health, and each one in detail."],
  ["/explore", "Explore", "Chart any metric by host or label, over any range."],
  ["/dashboards", "Dashboards", "Saved panels of metrics, shared with everyone."],
  ["/logs", "Logs", "Search and filter what services wrote."],
  ["/traces", "Traces", "Follow one request through every service it touched."],
  ["/services", "Services", "Rate, errors and latency of every traced service."],
  ["/service-map", "Service map", "Which services and databases call which."],
  ["/uptime", "Uptime", "URLs probed on a schedule, and how often they answered."],
  ["/slos", "SLOs", "Promises over a rolling window, and how much error budget is left."],
  ["/drafts", "Drafts", "Alerts waiting to become incidents."],
  ["/silences", "Silences", "Mute a service’s pages during maintenance."],
  [
    "/admin/alert-rules",
    "Alert rules",
    "Threshold, anomaly, absence and log rules, and proposals.",
  ],
  ["/admin/channels", "Chat channels", "Slack, Teams and webhooks paged as alerts fire."],
] as const;

function Links({
  items,
}: {
  items: readonly (readonly [string, string, string])[];
}) {
  return (
    <ul>
      {items.map(([href, label, hint]) => (
        <li key={href}>
          <Link href={href}>{label}</Link>
          <span>{hint}</span>
        </li>
      ))}
    </ul>
  );
}

export default function HomePage() {
  return (
    <main className="home">
      <section className="hero">
        <div>
          <h1>InfraWatch</h1>
          <p>
            Unified observability, incident management and root cause analysis.
          </p>
          <div className="actions">
            <Link className="button" href="/incidents">
              Open incidents
            </Link>
            <Link className="button" href="/login">
              Sign in
            </Link>
          </div>
        </div>
        <figure className="photo">
          <Image
            src={racks}
            width={1600}
            height={1066}
            alt="Rows of server racks with status lights in a dark server room"
            priority
            sizes="(max-width: 52rem) 100vw, 55vw"
          />
          <figcaption>
            Photo:{" "}
            <a href="https://commons.wikimedia.org/wiki/File:NOIRLab_HQ_Server_Racks_(6V6A0395-CC).jpg">
              NOIRLab/NSF/AURA/T. Slovinský
            </a>
            , CC BY 4.0, Wikimedia Commons
          </figcaption>
        </figure>
      </section>
      <div className="index">
        <section aria-labelledby="ticketing">
          <h2 id="ticketing">Ticketing</h2>
          <Links items={TICKETING} />
        </section>
        <section aria-labelledby="observability">
          <h2 id="observability">Observability</h2>
          <Links items={OBSERVABILITY} />
        </section>
      </div>
    </main>
  );
}
