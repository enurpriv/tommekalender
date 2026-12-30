// Tjenestearbeider: gjør at Tømmekalender kan installeres som app og åpnes uten internett.
// Den spør ALLTID nettet først, slik at datoene er ferske. Den lagrede kopien brukes bare når nettet mangler.
const LAGER = "tommekalender-v1";
const FILER = ["./", "manifest.json", "icon-180.png", "icon-192.png", "icon-512.png", "tommedager.json"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(LAGER).then(c => c.addAll(FILER.map(f => new Request(f, { cache: "reload" })))));
  self.skipWaiting();
});

// Rydder bort eldre kopier av dette programmet. Andre programmer på samme adresse røres ikke.
self.addEventListener("activate", e => e.waitUntil((async () => {
  for (const navn of await caches.keys())
    if (navn.startsWith("tommekalender-") && navn !== LAGER) await caches.delete(navn);
  await self.clients.claim();
})()));

self.addEventListener("fetch", e => {
  const adresse = new URL(e.request.url);
  // Kalenderfila (.ics) og andre nettsteder går rett til nettet.
  if (e.request.method !== "GET" || adresse.origin !== location.origin || adresse.pathname.endsWith(".ics")) return;
  e.respondWith((async () => {
    const lager = await caches.open(LAGER);
    try {
      const svar = await fetch(e.request, { cache: "no-cache" });  // sjekker alltid om fila er endret
      if (svar.ok) e.waitUntil(lager.put(e.request, svar.clone()));
      return svar;
    } catch (feil) {
      const kopi = await lager.match(e.request, { ignoreSearch: true });
      if (!kopi) throw feil;
      // Merker kopien, slik at siden kan si fra om at den viser lagrede datoer.
      const hoder = new Headers(kopi.headers);
      hoder.set("X-Lagret-Kopi", "1");
      return new Response(kopi.body, { status: kopi.status, headers: hoder });
    }
  })());
});
