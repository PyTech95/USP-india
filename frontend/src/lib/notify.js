// Messages in the corner of the screen (sonner). The library is loaded only when someone signed in is using the
// website or the admin (see ToasterGate in App.js), so visitors do not download it.
export const TOASTER_EVENT = "usp:toaster";
const load = () => import("sonner");
const show = (kind) => (...args) => {
  window.dispatchEvent(new Event(TOASTER_EVENT)); // make sure the message area is there to show it
  return load().then((m) => new Promise((done) => setTimeout(() => done(m.toast[kind](...args)), 120)));
};
export const notify = { warning: show("warning"), error: show("error"), success: show("success") };
