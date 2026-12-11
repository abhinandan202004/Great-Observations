"use client";

import { type FormEvent, useEffect, useId, useRef, useState } from "react";
import { call, deleteJson, formatTime, getJson, postJson } from "@/lib/api";
import { useUserInvalid } from "@/lib/user-invalid";

type Kind = "slack" | "teams" | "webhook";
type Channel = {
  id: string;
  team_id: string;
  team: string;
  name: string;
  kind: Kind;
  url: string; // masked by the API
  enabled: boolean;
  min_severity: string; // pages for this severity and worse
  last_sent_at: string | null;
  last_error: string | null;
};
type Team = { id: string; name: string };

const KINDS: Record<Kind, string> = {
  slack: "Slack",
  teams: "Microsoft Teams",
  webhook: "Webhook (signed JSON)",
};
const HINTS: Record<Kind, string> = {
  slack: "From a Slack incoming webhook: https://hooks.slack.com/services/…",
  teams: "From a Teams workflow, “Post to a channel when a webhook request is received”.",
  webhook: "Any public https URL, such as PagerDuty, Opsgenie or your own automation.",
};
// A channel pages for its minimum severity and everything worse.
const PAGES_FOR: Record<string, string> = {
  P1: "P1 only",
  P2: "P1 and P2",
  P3: "P1 to P3",
  P4: "Every alert",
};

function Status({ channel }: { channel: Channel }) {
  if (channel.last_error) return <>Failing, retrying: {channel.last_error}</>;
  if (channel.last_sent_at) return <>Last posted {formatTime(channel.last_sent_at)}</>;
  return <>Nothing posted yet</>;
}

export default function ChannelsPage() {
  const id = useId();
  const form = useRef<HTMLFormElement>(null);
  const confirm = useRef<HTMLDialogElement>(null);
  const [channels, setChannels] = useState<Channel[] | null>(null);
  const [teams, setTeams] = useState<Team[]>([]);
  const [kind, setKind] = useState<Kind>("slack");
  const [deleting, setDeleting] = useState<Channel | null>(null);
  const [message, setMessage] = useState("");
  // A new webhook's signing secret: the API returns it once, so it is shown once.
  const [secret, setSecret] = useState<{ name: string; value: string } | null>(null);
  const [copied, setCopied] = useState("");
  useUserInvalid(form);

  const load = () =>
    getJson<Channel[]>("/notification-channels")
      .then(setChannels)
      .catch((reason) => setMessage(String(reason)));

  useEffect(() => {
    load();
    getJson<Team[]>("/teams")
      .then(setTeams)
      .catch((reason) => setMessage(String(reason)));
  }, []);

  async function act(done: string, work: () => Promise<unknown>) {
    try {
      await work();
      setMessage(done);
      await load();
    } catch (reason) {
      setMessage(String(reason));
    }
  }

  async function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const target = event.currentTarget;
    const body = Object.fromEntries(new FormData(target));
    await act(`Added ${body.name}.`, async () => {
      const made = await postJson<Channel & { secret: string | null }>(
        "/notification-channels",
        body,
      );
      setSecret(made.secret ? { name: made.name, value: made.secret } : null);
      setCopied("");
      target.reset();
      setKind("slack");
    });
  }

  async function copySecret(value: string) {
    try {
      await navigator.clipboard.writeText(value);
      setCopied("Copied");
    } catch {
      setCopied("Copy failed; select the secret and copy it instead.");
    }
  }

  const unpaged = teams.filter(
    (team) => !channels?.some((c) => c.team_id === team.id && c.enabled),
  );
  const field = (name: string) => ({
    id: `${id}-${name}`,
    name,
    "data-error": `${id}-${name}-error`,
  });

  return (
    <main className="shell wide">
      <h1>Chat channels</h1>
      <p>
        Alerts post to the owning team’s channels the moment they fire, from each channel’s
        chosen severity up. Services without a team page the Unassigned team.
      </p>
      <p role="status">{message}</p>

      {secret && (
        <section aria-labelledby={`${id}-secret`} className="stack">
          <h2 id={`${id}-secret`}>Signing secret for {secret.name}</h2>
          <p>
            Copy it now: it is not shown again. Each post carries <code>X-InfraWatch-Timestamp</code>{" "}
            and <code>X-InfraWatch-Signature</code>, which is <code>sha256=</code> and the
            HMAC-SHA256, keyed with this secret, of the timestamp, a full stop and the raw body.
          </p>
          <p>
            <code id={`${id}-secret-value`}>{secret.value}</code>
          </p>
          <div className="filters">
            <button type="button" onClick={() => copySecret(secret.value)}>
              Copy secret
            </button>
            <span role="status">{copied}</span>
            <button type="button" onClick={() => setSecret(null)}>
              I have saved it
            </button>
          </div>
        </section>
      )}

      {channels && (
        <section aria-labelledby={`${id}-list`}>
          <h2 id={`${id}-list`}>Channels</h2>
          {unpaged.length > 0 && (
            <p>Not paged: {unpaged.map((team) => team.name).join(", ")}.</p>
          )}
          {channels.length === 0 ? (
            <p>No channels yet. Add one below.</p>
          ) : (
            <div className="table-wrapper" role="region" aria-labelledby={`${id}-list`} tabIndex={0}>
              <table>
                <thead>
                  <tr>
                    <th scope="col">Team</th>
                    <th scope="col">Channel</th>
                    <th scope="col">Posts to</th>
                    <th scope="col">Pages for</th>
                    <th scope="col">Delivery</th>
                    <th scope="col">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {channels.map((channel) => (
                    <tr key={channel.id}>
                      <td>{channel.team}</td>
                      <th scope="row">
                        {channel.name}
                        <br />
                        <small>{KINDS[channel.kind]}</small>
                      </th>
                      <td>
                        <code>{channel.url}</code>
                      </td>
                      <td>
                        <label className="visually-hidden" htmlFor={`${id}-pages-${channel.id}`}>
                          Pages for, on {channel.name}
                        </label>
                        <select
                          id={`${id}-pages-${channel.id}`}
                          value={channel.min_severity}
                          onChange={(e) =>
                            act(
                              `${channel.name} now pages for ${PAGES_FOR[e.target.value]}.`,
                              () =>
                                call("PATCH", `/notification-channels/${channel.id}`, {
                                  min_severity: e.target.value,
                                }),
                            )
                          }
                        >
                          {Object.entries(PAGES_FOR).map(([value, label]) => (
                            <option key={value} value={value}>
                              {label}
                            </option>
                          ))}
                        </select>
                      </td>
                      <td>
                        <Status channel={channel} />
                      </td>
                      <td>
                        <div className="filters">
                          <label className="check">
                            <input
                              type="checkbox"
                              checked={channel.enabled}
                              onChange={(e) =>
                                act(
                                  `${channel.name} is ${e.target.checked ? "on" : "off"}.`,
                                  () =>
                                    call("PATCH", `/notification-channels/${channel.id}`, {
                                      enabled: e.target.checked,
                                    }),
                                )
                              }
                            />
                            On
                          </label>
                          <button
                            type="button"
                            aria-label={`Send a test to ${channel.name}`}
                            onClick={() =>
                              act(`Test queued for ${channel.name}; it posts within seconds.`, () =>
                                postJson(`/notification-channels/${channel.id}/test`, {}),
                              )
                            }
                          >
                            Send test
                          </button>
                          <button
                            type="button"
                            aria-label={`Delete ${channel.name}`}
                            onClick={() => {
                              setDeleting(channel);
                              confirm.current?.showModal();
                            }}
                          >
                            Delete
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      <section aria-labelledby={`${id}-add`}>
        <h2 id={`${id}-add`}>Add a channel</h2>
        <form ref={form} className="stack" onSubmit={add} aria-labelledby={`${id}-add`}>
          <div className="field">
            <label htmlFor={`${id}-team_id`}>Team</label>
            <select {...field("team_id")} required defaultValue="">
              <option value="" disabled>
                Choose a team
              </option>
              {teams.map((team) => (
                <option key={team.id} value={team.id}>
                  {team.name}
                </option>
              ))}
            </select>
            <p id={`${id}-team_id-error`} className="error-msg">
              <span role="img" aria-label="Error" className="error-icon" /> Choose the team to
              page.
            </p>
          </div>
          <div className="field">
            <label htmlFor={`${id}-name`}>Name</label>
            <input {...field("name")} required maxLength={80} placeholder="#prod-alerts" />
            <p id={`${id}-name-error`} className="error-msg">
              <span role="img" aria-label="Error" className="error-icon" /> Name the channel.
            </p>
          </div>
          <div className="field">
            <label htmlFor={`${id}-kind`}>Service</label>
            <select {...field("kind")} value={kind} onChange={(e) => setKind(e.target.value as Kind)}>
              {Object.entries(KINDS).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor={`${id}-min_severity`}>Page for</label>
            <select {...field("min_severity")} defaultValue="P2">
              {Object.entries(PAGES_FOR).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor={`${id}-url`}>Webhook URL</label>
            <span id={`${id}-url-hint`} className="status">
              {HINTS[kind]}
            </span>
            <input
              {...field("url")}
              type="url"
              required
              autoComplete="off"
              aria-describedby={`${id}-url-hint`}
            />
            <p id={`${id}-url-error`} className="error-msg">
              <span role="img" aria-label="Error" className="error-icon" /> Paste the webhook URL,
              starting with https://.
            </p>
          </div>
          <button type="submit">Add channel</button>
        </form>
      </section>

      <dialog
        ref={confirm}
        aria-labelledby={`${id}-confirm`}
        onClose={(e) => {
          const target = deleting;
          if (e.currentTarget.returnValue === "delete" && target) {
            act(`Deleted ${target.name}.`, () =>
              deleteJson(`/notification-channels/${target.id}`),
            );
          }
          e.currentTarget.returnValue = "";
        }}
      >
        <h1 id={`${id}-confirm`}>Delete {deleting?.name}?</h1>
        <p>{deleting?.team} stops being paged there. Posts not yet sent are dropped.</p>
        <form method="dialog" className="filters">
          <button value="cancel" autoFocus>
            Keep it
          </button>
          <button value="delete">Delete</button>
        </form>
      </dialog>
    </main>
  );
}
