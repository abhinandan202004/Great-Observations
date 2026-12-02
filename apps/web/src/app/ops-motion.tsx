"use client";

import { useEffect, useRef, useState } from "react";

// The ribbon the pulse travels along; the rings sit on it.
const CORE =
  "M0 92 C 120 40, 220 132, 340 84 S 560 30, 680 92 S 900 142, 1020 72 S 1160 56, 1200 80";
const GLYPHS = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#%&*+=<>/";
const SCRAMBLE_MS = 360;

/** Pointer-only text scramble, as in the reference video; the accessible name never changes. */
function scramble(element: HTMLElement) {
  const node = element.firstChild;
  if (
    element.dataset.scrambling ||
    element.childNodes.length !== 1 ||
    node?.nodeType !== Node.TEXT_NODE
  )
    return;
  const text = node.nodeValue ?? "";
  if (!text.trim()) return;
  const hadLabel = element.hasAttribute("aria-label");
  if (!hadLabel) element.setAttribute("aria-label", text);
  element.dataset.scrambling = "";
  element.style.minInlineSize = `${element.getBoundingClientRect().width}px`;
  const start = performance.now();
  let written = text;
  const finish = () => {
    // React may have changed the label meanwhile (a click); only restore what we wrote over.
    if (node.nodeValue === written) node.nodeValue = text;
    if (!hadLabel) element.removeAttribute("aria-label");
    element.style.minInlineSize = "";
    delete element.dataset.scrambling;
    element.removeEventListener("pointerdown", finish);
  };
  element.addEventListener("pointerdown", finish);
  const frame = (now: number) => {
    if (!("scrambling" in element.dataset)) return;
    const shown = Math.floor(((now - start) / SCRAMBLE_MS) * text.length);
    if (shown >= text.length || node.nodeValue !== written) return finish();
    written = [...text]
      .map((char, i) =>
        i < shown || char === " "
          ? char
          : GLYPHS[Math.floor(Math.random() * GLYPHS.length)],
      )
      .join("");
    node.nodeValue = written;
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}

/** The observability band: a live-signal ribbon that draws in, a heartbeat pulse travelling along
 * it and rings marking where anomalies would surface. Decorative; shown only on ops pages. */
export function SignalStream() {
  const svg = useRef<SVGSVGElement>(null);
  const [allowed, setAllowed] = useState(false);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    const motion = matchMedia("(prefers-reduced-motion: no-preference)");
    const sync = () => setAllowed(motion.matches);
    sync();
    motion.addEventListener("change", sync);
    return () => motion.removeEventListener("change", sync);
  }, []);

  useEffect(() => {
    const element = svg.current;
    const travel = element?.querySelector("animateMotion");
    if (!element || !travel) return;
    if (allowed && !paused) {
      if (element.dataset.running === undefined) travel.beginElement();
      element.dataset.running = "";
      element.unpauseAnimations();
    } else {
      element.pauseAnimations();
    }
  }, [allowed, paused]);

  // Scramble on hover and a spotlight that follows the pointer over cards, ops pages only.
  useEffect(() => {
    if (!allowed || !matchMedia("(hover: hover)").matches) return;
    const ops = () => document.querySelector('main[data-theme="ops"]') !== null;
    const over = (event: PointerEvent) => {
      const target = (event.target as Element).closest<HTMLElement>(
        "button, .site-nav a",
      );
      if (target && ops()) scramble(target);
    };
    const move = (event: PointerEvent) => {
      const card = (event.target as Element).closest<HTMLElement>(
        'main[data-theme="ops"] :is(.task, .alert-figure, .host-tile, section)',
      );
      if (!card) return;
      const rect = card.getBoundingClientRect();
      card.style.setProperty("--mouse-x", `${event.clientX - rect.left}px`);
      card.style.setProperty("--mouse-y", `${event.clientY - rect.top}px`);
    };
    document.addEventListener("pointerover", over);
    document.addEventListener("pointermove", move, { passive: true });
    return () => {
      document.removeEventListener("pointerover", over);
      document.removeEventListener("pointermove", move);
    };
  }, [allowed]);

  return (
    <div className="signal-stream" data-paused={paused || undefined}>
      <svg
        ref={svg}
        viewBox="0 0 1200 160"
        preserveAspectRatio="xMidYMid slice"
        aria-hidden="true"
        focusable="false"
      >
        <defs>
          <pattern
            id="stream-ticks"
            width="12"
            height="14"
            patternUnits="userSpaceOnUse"
          >
            <rect className="tick" width="1.5" height="14" />
          </pattern>
        </defs>
        <g className="stream-ribbons">
          <path className="ribbon-band" d={CORE} transform="translate(0 26)" />
          <path className="ribbon-band" d={CORE} />
          <path className="ribbon-edge" d={CORE} transform="translate(0 -9)" />
          <path className="ribbon-edge" d={CORE} transform="translate(0 9)" />
          <path id="stream-core" className="ribbon-core" d={CORE} />
          <g className="ring ring-alert" transform="translate(680 92)">
            <circle className="ring-pulse" r="10" />
            <circle r="10" />
          </g>
          <g className="ring" transform="translate(1020 72)">
            <circle className="ring-pulse" r="9" />
            <circle r="9" />
          </g>
          <g className="pulse">
            <path d="M-30 0 H-12 L-6 -26 L2 20 L8 -10 L13 0 H30" />
            <animateMotion
              dur="6s"
              begin="indefinite"
              repeatCount="indefinite"
              rotate="auto"
            >
              <mpath href="#stream-core" />
            </animateMotion>
          </g>
        </g>
        <rect
          className="ticks"
          x="0"
          y="142"
          width="1200"
          height="14"
          fill="url(#stream-ticks)"
        />
        <rect className="tick-mark" x="204" y="140" width="8" height="18" />
        <rect
          className="tick-mark tick-mark-2"
          x="564"
          y="140"
          width="10"
          height="18"
        />
        <rect className="tick-mark" x="948" y="140" width="6" height="18" />
      </svg>
      {allowed && (
        <button
          type="button"
          className="stream-toggle"
          onClick={() => setPaused(!paused)}
        >
          {paused ? "Play animation" : "Pause animation"}
        </button>
      )}
    </div>
  );
}
