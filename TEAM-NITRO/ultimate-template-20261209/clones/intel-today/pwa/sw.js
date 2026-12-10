/* The Ultimate Template — service worker (harvested pattern: wisdom-story book cure pwa/sw.js, BOOK FIX 12).
   Network-first: the book is a living page and always serves fresh from
   the network; the cache is only an offline fallback for what the reader
   has already opened. No precache — the book file is ~100 MB by design
   (every painting travels inside it), so nothing is fetched until asked. */
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    fetch(e.request).then(function (res) {
      var copy = res.clone();
      caches.open('naya-ultimate-template').then(function (c) { c.put(e.request, copy); });
      return res;
    }).catch(function () { return caches.match(e.request); })
  );
});
