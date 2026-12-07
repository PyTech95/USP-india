// Rich text descendants can have their own !important design rules. Apply an
// explicit editor choice to the actual text nodes, and restore originals on reset.
const originals = new WeakMap();
const keys = ["fontSize", "fontWeight", "fontStyle", "color", "textAlign", "textTransform", "lineHeight", "letterSpacing"];
const kebab = (key) => key.replace(/[A-Z]/g, (letter) => `-${letter.toLowerCase()}`);
// A size typed in the editor is shown exactly on every desktop and laptop screen. Only on
// tablets and phones (fluid mode, where --fz-exact is 0) do large headings (24px and up)
// scale down smoothly with the screen; body-size text stays as typed (phones: see below). A very large
// heading is also kept to 11% of the page width there, so its longest word fits on a phone.
// On phones (--fz-phone is 1, see styles/phone.css) body text typed at 17 to 19px is shown at the
// phone body size of the page designs (16px), so paragraphs sized in the editor match the ones
// next to them; larger statements (20 to 23px) come down to 18 or 19px. 16px and smaller stay as typed.
const phoneBody = (v) => (v <= 16 ? v : v < 20 ? 16 : v < 22 ? 18 : 19);
const fluidSize = (value) => {
  const m = /^(\d+(?:\.\d+)?)px$/.exec(String(value).trim());
  if (!m) return String(value);
  const v = parseFloat(m[1]);
  if (v < 24) return phoneBody(v) === v ? String(value) : `calc(${v}px + ${phoneBody(v) - v}px * var(--fz-phone, 0))`;
  const r = (n) => Math.round(n * 100) / 100;
  return `max(calc(${v}px * var(--fz-exact, 1)), min(${v}px, max(${r(v * 0.65)}px, calc(2.4 * var(--cq, 1cqw) + ${r(v * 0.45)}px)), max(24px, 11 * var(--cq, 1cqw))))`;
};
// A tight line height chosen for a line that fits on one row of the desktop design would make its
// lines run into each other once the text wraps on a tablet or phone: there it is at least 1.3.
const fluidLineHeight = (value) => {
  const n = Number(String(value).trim());
  return Number.isFinite(n) && n > 0 && n < 1.2 ? `max(${n}, calc(1.3 - 1.3 * var(--fz-exact, 1)))` : String(value);
};
// Text set to the right on the desktop design reads from the left on phones (--ed-align-end, phone.css).
const fluidAlign = (value) => (String(value).trim() === "right" ? "var(--ed-align-end, right)" : String(value));
const fluidValue = (key, value) => (key === "fontSize" ? fluidSize(value) : key === "lineHeight" ? fluidLineHeight(value) : key === "textAlign" ? fluidAlign(value) : String(value));
export function applyTypography(node, styles = {}) {
  if (!node) return;
  const previous = originals.get(node) || [];
  previous.forEach(([el, property, value, priority]) => {
    if (value) el.style.setProperty(property, value, priority);
    else el.style.removeProperty(property);
  });
  const next = [];
  const descendants = [...node.querySelectorAll("p,span,a,strong,em,b,i,h1,h2,h3,h4,li,blockquote,time,cite")]
    .filter((el) => !el.closest("[data-edit]") || el.closest("[data-edit]") === node);
  [node, ...descendants].forEach((el) => keys.forEach((key) => {
    const value = styles[key];
    if (value === undefined || value === null || value === "") return;
    const property = kebab(key);
    next.push([el, property, el.style.getPropertyValue(property), el.style.getPropertyPriority(property)]);
    el.style.setProperty(property, fluidValue(key, value), "important");
  }));
  originals.set(node, next);
}