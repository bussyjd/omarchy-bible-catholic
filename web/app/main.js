// Start: appearance, the first route, and the service worker.
import { M, state, settings, applyAppearance } from "./core.js";
import { render, hashFor } from "./app.js";

applyAppearance();

// With no address to honour, open where the reader left off, under the verse
// of the day the first time each day. A link to a verse goes straight there.
if (location.hash.length < 3) {
  const last = state.last || {};
  const place = {
    tid: M.translationMeta(state.translation) ? state.translation : "kjv",
    book: M.canonBook(last.book) ? last.book : "jhn", chapter: last.chapter || 3, verse: 0
  };
  const splash = settings.daily && settings.lastSplash !== M.dateKey(new Date());
  history.replaceState({ n: 0 }, "", hashFor(place, splash ? "today" : "", {}));
} else if (!history.state) {
  history.replaceState({ n: 0 }, "", location.href);
}
render();

if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost" || location.hostname === "127.0.0.1")) {
  // On a first visit the chapter is fetched before the worker is in charge, so
  // it would not be kept. Once the worker is ready, the same addresses are asked
  // for again (they come from the browser's own cache) and it keeps them.
  const first = !navigator.serviceWorker.controller;
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("sw.js").catch(() => {});
    if (!first) return;
    navigator.serviceWorker.ready.then(() => setTimeout(() => {
      performance.getEntriesByType("resource").map((entry) => entry.name)
        .filter((url) => url.indexOf("/data/") > 0 && url.indexOf("all.json") < 0)
        .forEach((url) => { fetch(url).catch(() => {}); });
    }, 600)).catch(() => {});
  });
}
