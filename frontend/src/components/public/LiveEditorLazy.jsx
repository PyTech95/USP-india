import { lazy, Suspense, useEffect, useState } from "react";
import { useLiveEditor } from "./editor/LiveEditorProvider";

// The live editor (and its photo library) is loaded only for an editor who switches it on, so visitors never
// download it. Once loaded it stays mounted, so closing the editor can still discard unsaved changes.
const PageEditorImpl = lazy(() => import("./LiveEditor").then((m) => ({ default: m.LiveEditor })));
const SiteChromeImpl = lazy(() => import("./editor/SiteChromeEditor").then((m) => ({ default: m.SiteChromeEditor })));
const HeaderImpl = lazy(() => import("./editor/HeaderEditor").then((m) => ({ default: m.HeaderEditor })));

function useWanted() {
  const { enabled } = useLiveEditor();
  const [wanted, setWanted] = useState(!!enabled);
  useEffect(() => { if (enabled) setWanted(true); }, [enabled]);
  return wanted || !!enabled;
}

export function LiveEditor(props) {
  if (!useWanted()) return null;
  return <Suspense fallback={null}><PageEditorImpl {...props} /></Suspense>;
}

export function SiteEditors() {
  if (!useWanted()) return null;
  return <Suspense fallback={null}><SiteChromeImpl /><HeaderImpl /></Suspense>;
}
