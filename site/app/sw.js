// The build injects the complete list of static files and a content-specific cache ID.
// A new worker waits for open tabs to close. Each tab keeps a matching HTML/JS/CSS set.
const CACHE_PREFIX = 'novafit-web-' + self.registration.scope + ':';
const CACHE = CACHE_PREFIX + '8ddb35762bdc3d06';
const CORE_SHELL = [
  "./assets/index-BNh2T_CZ.js",
  "./assets/index-DJ7SVjuV.css",
  "./index.html",
  "./manifest.webmanifest",
  "./novafit-icon-192.png",
  "./novafit-icon-512.png"
];
const files = new Set(CORE_SHELL.map((file) => new URL(file, self.registration.scope).href));
const index = new URL('./index.html', self.registration.scope).href;

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) =>
    cache.addAll([...files].map((url) => new Request(url, { cache: 'reload' }))),
  ));
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) {
      if (key.startsWith(CACHE_PREFIX) && key !== CACHE) await caches.delete(key);
    }
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  // Never use a query string as a cache key or cache a user's arbitrary request.
  url.search = '';
  url.hash = '';
  const key = request.mode === 'navigate' && url.href === self.registration.scope ? index : url.href;
  if (!files.has(key)) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    return await cache.match(key) || fetch(request);
  })());
});
