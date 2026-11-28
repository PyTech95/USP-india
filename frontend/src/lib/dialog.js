import { useEffect, useState } from "react";

// The pop-up library (Radix Dialog) for the website's pop-ups (team stories, films): loaded once the page has
// finished loading, so it is not part of the first download but is ready before anyone clicks.
let loaded = null;
let loading = null;
export const loadDialog = () => loading || (loading = import("@radix-ui/react-dialog").then((m) => (loaded = m)));
const idle = (fn) => (window.requestIdleCallback ? window.requestIdleCallback(fn, { timeout: 2500 }) : setTimeout(fn, 1200));

// The library, or null while it is loading; `now` loads it straight away (a pop-up was asked for).
export function useDialog(now = false) {
  const [mod, setMod] = useState(loaded);
  useEffect(() => {
    if (mod) return undefined;
    let alive = true;
    const go = () => loadDialog().then((m) => { if (alive) setMod(m); }, () => {});
    if (now) go();
    else if (document.readyState === "complete") idle(go);
    else window.addEventListener("load", () => idle(go), { once: true });
    return () => { alive = false; };
  }, [mod, now]);
  return mod;
}
