"use client";

import Image from "next/image";
import { type FormEvent, useState } from "react";
import switches from "@/assets/network-switches.webp";
import { postJson } from "@/lib/api";

export default function RequestAccessPage() {
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    try {
      await postJson("/access-requests", {
        display_name: String(form.get("display_name")),
        email: String(form.get("email")),
      });
      setSent(true);
    } catch (reason) {
      setError(String(reason));
    }
  }

  return (
    <main className="auth">
      <div>
        <h1>Request access</h1>
        {sent ? (
          <p role="status">Request sent. An administrator will review it.</p>
        ) : (
          <form onSubmit={submit}>
            <label>
              Name <input name="display_name" required maxLength={100} />
            </label>
            <label>
              Email <input type="email" name="email" required maxLength={254} />
            </label>
            <button type="submit">Send request</button>
          </form>
        )}
        {error && <p role="alert">{error}</p>}
      </div>
      <figure className="photo">
        <Image
          src={switches}
          width={1280}
          height={852}
          alt="Ethernet cables plugged into the ports of a network switch"
          sizes="(max-width: 52rem) 100vw, 50vw"
        />
        <figcaption>
          Photo:{" "}
          <a href="https://commons.wikimedia.org/wiki/File:Network_switches.jpg">ShakataGaNai</a>,
          CC BY-SA 3.0, Wikimedia Commons
        </figcaption>
      </figure>
    </main>
  );
}
