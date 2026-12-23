/* The server fills in the two placeholders from the actual files, so any change to a file is a new version. */
const VERSION = '__VERSION__', FILES = __FILES__, CACHE = `svaraganit-${VERSION}`;
self.addEventListener('install', e => {
  e.waitUntil((async () => { const c = await caches.open(CACHE); await c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))); if (!self.registration.active) await self.skipWaiting(); })());
});
self.addEventListener('message', e => { if (e.data === 'update') self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil((async () => { for (const k of await caches.keys()) if (k.startsWith('svaraganit-') && k !== CACHE) await caches.delete(k); await self.clients.claim(); })());
});
/* App files come from the cache as one consistent set. The API is never cached. */
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || !FILES.includes(u.pathname)) return;
  e.respondWith((async () => (await (await caches.open(CACHE)).match(u.pathname)) || fetch(e.request))());
});
