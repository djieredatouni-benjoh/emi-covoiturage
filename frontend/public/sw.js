// Service worker minimal : met en cache la coquille de l'application (installation PWA, ENF-04).
// Les appels à l'API ne sont jamais mis en cache : les places restantes doivent toujours être à jour.
const CACHE = 'emi-covoiturage-v1'
const COQUILLE = ['/', '/manifest.webmanifest', '/icon-192.png', '/icon-512.png']

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(COQUILLE)))
  self.skipWaiting()
})

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((cles) => Promise.all(cles.filter((k) => k !== CACHE).map((k) => caches.delete(k)))),
  )
  self.clients.claim()
})

self.addEventListener('fetch', (e) => {
  const req = e.request
  const url = new URL(req.url)
  if (req.method !== 'GET' || url.origin !== self.location.origin) return
  if (req.mode === 'navigate') {
    // Navigation : réseau d'abord, coquille en secours hors connexion
    e.respondWith(fetch(req).catch(() => caches.match('/')))
    return
  }
  e.respondWith(
    caches.match(req).then(
      (hit) =>
        hit ||
        fetch(req).then((res) => {
          const copie = res.clone()
          caches.open(CACHE).then((c) => c.put(req, copie))
          return res
        }),
    ),
  )
})
