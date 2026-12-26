// Keeps the whole app on the device, so it opens without a connection. BUILD is set by build-web.sh.
const CACHE = 'transfuse-7511a80a2b6b'
const FILES = ['./', 'page.css', 'main.js', 'scene.js', 'icon.svg', 'transfuse.wasm',
  ...['latin', 'latin-ext'].map(set => `fonts/plus-jakarta-sans-${set}-wght-normal.woff2`),
  'vendor/ui.wgsl', ...['abi', 'editor', 'host', 'render', 'trap', 'window'].map(name => `vendor/${name}.js`)]

addEventListener('install', e => {
  skipWaiting()
  e.waitUntil(caches.open(CACHE).then(cache => cache.addAll(FILES.map(url => new Request(url, { cache: 'reload' })))))
})
addEventListener('activate', e => e.waitUntil((async () => {
  for (const key of await caches.keys()) if (key.startsWith('transfuse-') && key !== CACHE) await caches.delete(key)
  await clients.claim()
})()))
addEventListener('fetch', e => {
  if (e.request.method === 'GET' && new URL(e.request.url).origin === location.origin)
    e.respondWith(caches.open(CACHE).then(cache => cache.match(e.request)).then(hit => hit ?? fetch(e.request)))
})
