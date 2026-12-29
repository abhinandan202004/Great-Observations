import { getJson, postJson } from "./api";

/** What the worker answered: the draft's fields (or the proposal's), and who wrote it. */
export type Drafted<T> = {
  id: string;
  provider: string | null;
  model: string | null;
  output: T;
};

type Asked<T> = Omit<Drafted<T>, "output"> & {
  state: "none" | "pending" | "ready" | "unavailable";
  output: T | null;
  error: string | null;
};

const WAIT_MS = 2000;
const TRIES = 30; // the worker looks every 2 s; a model call can take most of a minute

/** Ask the AI, and wait for the worker's answer. Rejects with the reason there is none. */
export async function askAi<T>(path: string): Promise<Drafted<T>> {
  await postJson(path, {});
  for (let tries = 0; tries < TRIES; tries++) {
    const asked = await getJson<Asked<T>>(path);
    if (asked.state === "ready" && asked.output) return { ...asked, output: asked.output };
    if (asked.state === "unavailable") {
      // Stored as "LookupError: reason"; the class name means nothing to the reader.
      throw new Error(asked.error?.replace(/^\w+: /, "") ?? "The AI gave no answer");
    }
    await new Promise((resolve) => setTimeout(resolve, WAIT_MS));
  }
  throw new Error("The AI has not answered within a minute. Try again later");
}
