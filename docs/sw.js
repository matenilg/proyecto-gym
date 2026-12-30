// Archivo GENERADO por construir_web.py: no editar a mano.
const PREFIJO = "fornnido-v1";  // todos los cachés de la v1 empiezan así
const CACHE = PREFIJO;
const ESPERA_MAXIMA_MS = 4000;

self.addEventListener("install", () => self.skipWaiting());

self.addEventListener("activate", (evento) => {
  evento.waitUntil((async () => {
    for (const nombre of await caches.keys()) {
      // Solo cachés anteriores de la v1; los de la v2 (mismo dominio) no se tocan.
      if (nombre.startsWith(PREFIJO) && nombre !== CACHE) await caches.delete(nombre);
    }
    await self.clients.claim();
  })());
});

async function guardar(pedido, respuesta) {
  if (respuesta.ok || respuesta.type === "opaque") {
    const cache = await caches.open(CACHE);
    await cache.put(pedido, respuesta);
  }
}

function conLimite(promesa, ms) {
  return new Promise((resolver, rechazar) => {
    const reloj = setTimeout(() => rechazar(new Error("sin respuesta")), ms);
    promesa.then((v) => { clearTimeout(reloj); resolver(v); },
                 (e) => { clearTimeout(reloj); rechazar(e); });
  });
}

async function primeroInternet(pedido) {
  const descarga = fetch(pedido).then((respuesta) => {
    guardar(pedido, respuesta.clone());
    return respuesta;
  });
  try {
    return await conLimite(descarga, ESPERA_MAXIMA_MS);
  } catch {
    const guardada = await caches.match(pedido, { ignoreSearch: true }) || await paginaGemela(pedido);
    return guardada || descarga;  // sin copia: se sigue esperando a internet
  }
}

// "./" e "./index.html" son la misma página. La app instalada ahora abre "index.html", pero la copia
// guardada puede estar con el otro nombre: sin internet, se usa la que haya.
async function paginaGemela(pedido) {
  if (pedido.mode !== "navigate") return undefined;
  const carpeta = new URL("./", self.location).href;
  const url = pedido.url.split(/[?#]/)[0];
  if (url === carpeta) return caches.match(carpeta + "index.html");
  if (url === carpeta + "index.html") return caches.match(carpeta);
  return undefined;
}

async function primeroGuardado(pedido) {
  const guardada = await caches.match(pedido);
  if (guardada) return guardada;
  const respuesta = await fetch(pedido);
  guardar(pedido, respuesta.clone());
  return respuesta;
}

self.addEventListener("fetch", (evento) => {
  const pedido = evento.request;
  const url = new URL(pedido.url);
  if (pedido.method !== "GET" || !url.protocol.startsWith("http")) return;
  // La carpeta v2/ es de la v2, que tiene su propio service worker: la v1 no la toca.
  if (url.origin === self.location.origin && url.pathname.startsWith(new URL("v2/", self.location).pathname)) return;
  evento.respondWith(url.origin === self.location.origin ? primeroInternet(pedido) : primeroGuardado(pedido));
});
