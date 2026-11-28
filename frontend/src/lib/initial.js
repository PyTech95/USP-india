import { api } from "./api";

// The server sends each page's data with the page itself (backend/ssr.py: initial_data), so the first view is drawn
// without asking the server again. Each piece is used once; anything later is fetched as usual.
let initial = null;
function load() {
  if (initial) return initial;
  try {
    const el = typeof document !== "undefined" && document.getElementById("usp-initial");
    initial = el ? JSON.parse(el.textContent) : {};
  } catch {
    initial = {};
  }
  return initial;
}

export function getPublic(path) {
  const data = load();
  if (Object.prototype.hasOwnProperty.call(data, path)) {
    const value = data[path];
    delete data[path];
    return Promise.resolve({ data: value });
  }
  return api.get(path);
}
