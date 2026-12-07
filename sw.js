/* Winter Arc offline cache. VERSION changes on every build. */
const VERSION = "wa-2026-12-07.083237";
const FILES = [
  "./",
  "index.html",
  "config.js",
  "manifest.webmanifest",
  "supabase-2.117.3.js",
  "icon-180.png",
  "icon-192.png",
  "icon-512.png",
  "maskable-512.png",
  "ChakraPetch-SemiBold.woff2",
  "ChakraPetch-SemiBoldItalic.woff2",
  "ChakraPetch-BoldItalic.woff2",
  "DelaGothicOne-Regular.woff2",
  "MPLUS1p-Regular.woff2",
  "MPLUS1p-Medium.woff2",
  "MPLUS1p-Bold.woff2",
  "MPLUS1p-ExtraBold.woff2"
];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
/* The page and config.js: network first, so an update shows up the moment it is online; the saved copy only when offline.
   Fonts, icons and the Supabase library: saved copy first (they never change within a version).
   Anything else (the Supabase API) goes straight to the network. */
const FRESH = /(\/|index\.html|config\.js|manifest\.webmanifest)$/;
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== self.location.origin) return;
  if (e.request.mode === "navigate" || FRESH.test(u.pathname)) {
    e.respondWith(fetch(e.request, {cache: "no-store"}).then(r => {
      if (r.ok) { const cp = r.clone(); caches.open(VERSION).then(c => c.put(e.request, cp)); }
      return r;
    }).catch(() => caches.match(e.request, {ignoreSearch: true}).then(h => h || caches.match("index.html"))));
    return;
  }
  e.respondWith(caches.match(e.request, {ignoreSearch: true}).then(hit => hit || fetch(e.request).then(r => {
    if (r.ok) { const cp = r.clone(); caches.open(VERSION).then(c => c.put(e.request, cp)); }
    return r;
  })));
});
