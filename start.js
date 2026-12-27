// Shared by index.html (the app) and parity.html (the reader comparison).
export const STLITE = 'https://cdn.jsdelivr.net/npm/@stlite/browser@1.14.0/build';

export async function saveForOffline() {
  if (!('serviceWorker' in navigator)) return false;   // plain http from another computer
  const registration = await navigator.serviceWorker.register('./sw.js');
  const failed = new Promise((_, reject) => {
    const worker = registration.installing;
    worker?.addEventListener('statechange', () => {
      if (worker.state !== 'redundant') return;
      caches.open('maternal-check-offline-flags').then((flags) => flags.match('/failed'))
        .then((note) => (note ? note.text() : ''))
        .then((what) => reject(new Error('saving the files did not finish ' + what)));
    });
  });
  await Promise.race([navigator.serviceWorker.ready, failed]);
  if (!navigator.serviceWorker.controller) {
    await new Promise((done) => navigator.serviceWorker.addEventListener('controllerchange', done, { once: true }));
  }
  return true;
}

export const absolute = (path) => new URL(path, location.href).href;

export async function appFiles() {
  const list = await (await fetch('./files.json')).json();
  const files = {};
  for (const name of list.files) files[name] = { url: absolute('./app/' + name) };
  return { files, config: list.config };
}

export async function ask(message) {   // talks to the service worker
  const channel = new MessageChannel();
  const reply = new Promise((done) => { channel.port1.onmessage = (event) => done(event.data); });
  navigator.serviceWorker.controller.postMessage(message, [channel.port2]);
  return reply;
}
