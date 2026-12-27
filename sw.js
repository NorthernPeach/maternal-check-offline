// app version: 1552ce961c20
// Keeps everything the app downloads, so it can start again with no internet.
const CACHE = 'maternal-check-offline-1';
const FLAGS = 'maternal-check-offline-flags';
// These addresses carry a version number, so a saved copy never goes stale.
const FIXED_HOSTS = ['cdn.jsdelivr.net', 'files.pythonhosted.org'];
const seen = [];   // what happened to each request, for the offline test

// On the first visit, save everything up front: the first page loads before this file
// is running, and screens nobody has opened yet would otherwise be missing offline.
self.addEventListener('install', (event) => event.waitUntil((async () => {
  const { urls } = await (await fetch('./precache.json', { cache: 'no-store' })).json();
  const cache = await caches.open(CACHE);
  const save = async (url) => {
    const index = url.startsWith('https://pypi.org/simple/');
    const own = url.startsWith('./') ? { cache: 'no-cache' } : {};
    const response = await fetch(url, index ? { headers: { Accept: 'application/vnd.pypi.simple.v1+json' } } : own);
    if (!response.ok) throw new Error(`could not save ${url}`);
    await cache.put(url, response);
  };
  for (let i = 0; i < urls.length; i += 12) await Promise.all(urls.slice(i, i + 12).map(save));
  await self.skipWaiting();
})()));
self.addEventListener('activate', (event) => event.waitUntil(self.clients.claim()));

// The test switch: refuse the network, exactly as if there were none.
const isCutOff = async () => !!(await (await caches.open(FLAGS)).match('/cut-off'));

self.addEventListener('message', (event) => {
  event.waitUntil((async () => {
    const flags = await caches.open(FLAGS);
    if (event.data === 'cut') { await flags.put('/cut-off', new Response('1')); seen.length = 0; }
    if (event.data === 'restore') await flags.delete('/cut-off');
    event.ports[0].postMessage({ cutOff: await isCutOff(), seen });
  })());
});

self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || url.pathname.startsWith('/photos/')) return;
  event.respondWith(answer(event.request, url));
});

async function answer(request, url) {
  const cache = await caches.open(CACHE);
  const saved = await cache.match(request, { ignoreVary: true });
  const note = (from) => seen.push({ from, url: request.url });
  if (saved && FIXED_HOSTS.includes(url.hostname)) { note('saved'); return saved; }
  if (!(await isCutOff())) {
    try {
      const response = await fetch(request);
      if (response.ok) await cache.put(request, response.clone());
      note('network');
      return response;
    } catch (error) {
      if (!saved) throw error;
    }
  }
  if (saved) { note('saved'); return saved; }
  note('MISSING');
  return new Response('not saved, and there is no network', { status: 503 });
}
