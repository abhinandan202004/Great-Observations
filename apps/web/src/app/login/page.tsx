"use client";

import Image from "next/image";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { type FormEvent, useState } from "react";
import switches from "@/assets/network-switches.webp";
import { signIn } from "@/lib/session";

export default function LoginPage() {
  const router = useRouter();
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    if (await signIn(String(form.get("email")), String(form.get("password")))) {
      router.push("/");
    } else {
      setError("Wrong email or password.");
    }
  }

  return (
    <main className="auth">
      <div>
        <h1>Sign in</h1>
        <form onSubmit={submit}>
          <label>
            Email <input type="email" name="email" required />
          </label>
          <label>
            Password <input type="password" name="password" required />
          </label>
          <button type="submit">Sign in</button>
        </form>
        {error && <p role="alert">{error}</p>}
        <p className="status">
          No account yet? <Link href="/request-access">Request access</Link>.
        </p>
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
