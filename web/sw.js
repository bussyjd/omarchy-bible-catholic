// The service worker. tools/build_web.py stamps the three placeholders below:
// the list of shell files, a hash of them, and a hash of the Scripture data.
// The shell is cached when the worker installs; a chapter (a book file) is
// cached the first time it is read, so everything opened once works offline.
const SHELL = "__SHELL__";
const SHELL_CACHE = "bible-shell-__VERSION__";
const DATA_CACHE = "bible-data-__DATA__";
const FONT_CACHE = "bible-fonts-1";
const KEEP = [SHELL_CACHE, DATA_CACHE, FONT_CACHE];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(SHELL_CACHE)
      .then((cache) => cache.addAll(SHELL.map((url) => new Request(url, { cache: "reload" }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key.startsWith("bible-") && !KEEP.includes(key)).map((key) => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

async function cacheFirst(cacheName, request) {
  const cache = await caches.open(cacheName);
  const hit = await cache.match(request);
  if (hit) return hit;
  const response = await fetch(request);
  if (response.status === 200) cache.put(request, response.clone());
  return response;
}

async function shell(request) {
  const cache = await caches.open(SHELL_CACHE);
  const hit = await cache.match(request, { ignoreSearch: true });
  if (hit) return hit;
  try {
    return await fetch(request);
  } catch (error) {
    if (request.mode === "navigate") {
      const page = await cache.match("./");
      if (page) return page;
    }
    throw error;
  }
}

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin === self.location.origin) {
    if (!url.pathname.startsWith(new URL("./", self.location.href).pathname)) return;
    if (url.pathname.includes("/data/")) event.respondWith(cacheFirst(DATA_CACHE, request));
    else event.respondWith(shell(request));
  } else if (url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com") {
    event.respondWith(cacheFirst(FONT_CACHE, request));
  }
});
