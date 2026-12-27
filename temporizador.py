"""Temporizador de descanso (Fase 3): parte solo al guardar una serie.

El reloj corre en JavaScript dentro de la página (componente v2 de Streamlit, sin iframe), no en Python:
si Python tuviera que redibujar la pantalla cada segundo, la app se pondría lenta en el teléfono.

- La hora de término se guarda en el teléfono (localStorage): recargar la pantalla no reinicia la cuenta.
- Mientras corre, la pantalla no se apaga (Wake Lock): si se apagara, Android pausaría el aviso.
- Al llegar a 0: vibra (sin sonido).
- Fijo abajo de la pantalla mientras está visible: no se pierde al bajar por la página.
- Botones: −30 s, +30 s y Saltar.
"""

import streamlit as st

HTML = """
<div class="descanso" hidden>
  <div class="fila">
    <span class="titulo">⏱️ Descanso</span>
    <span class="reloj">0:00</span>
  </div>
  <div class="pista"><div class="barra"></div></div>
  <div class="botones">
    <button class="menos">−30 s</button>
    <button class="mas">+30 s</button>
    <button class="saltar">Saltar</button>
  </div>
</div>
"""

# Colores de la paleta de Fornnido (.streamlit/config.toml).
CSS = """
.descanso { position: fixed; z-index: 999990; bottom: 0.75rem; left: 50%; transform: translateX(-50%);
            width: min(40rem, calc(100vw - 1.5rem)); box-sizing: border-box;
            border: 1px solid #4A3426; border-radius: 0.75rem; padding: 0.6rem 0.8rem;
            background: #2A1D17; color: #F3E7DB; font-family: inherit;
            box-shadow: 0 -4px 18px rgba(0, 0, 0, 0.55); }
.descanso.listo { border-color: #E8590C; background: #3A2014; }
.fila { display: flex; justify-content: space-between; align-items: baseline; }
.titulo { font-size: 0.95rem; }
.reloj { font-size: 2rem; font-weight: 700; font-variant-numeric: tabular-nums; }
.pista { height: 6px; background: #4A3426; border-radius: 3px; margin: 0.4rem 0 0.6rem; overflow: hidden; }
.barra { height: 100%; width: 0%; background: #E8590C; border-radius: 3px; }
.botones { display: flex; gap: 0.5rem; }
.botones button { flex: 1; padding: 0.45rem 0; border-radius: 0.5rem; border: 1px solid #4A3426;
                  background: #1C1410; color: #F3E7DB; font-size: 0.95rem; }
.botones button:active { background: #3A2817; }
"""

JS = """
const CLAVE = "fornnido_descanso";
const leer = () => { try { return JSON.parse(localStorage.getItem(CLAVE)) || {}; } catch (e) { return {}; } };
const guardar = (estado) => localStorage.setItem(CLAVE, JSON.stringify(estado));

export default function (component) {
  const { parentElement, data } = component;
  const raiz = parentElement.host || parentElement;
  if (raiz.__limpiar) raiz.__limpiar();  // por si se vuelve a montar: un solo reloj a la vez

  const caja = parentElement.querySelector(".descanso");
  const reloj = parentElement.querySelector(".reloj");
  const titulo = parentElement.querySelector(".titulo");
  const barra = parentElement.querySelector(".barra");

  let estado = leer();
  if (estado.token !== data.token) {  // serie nueva: parte una cuenta nueva
    estado = { token: data.token, fin: Date.now() + data.segundos * 1000, total: data.segundos,
               saltado: false, avisado: false };
    guardar(estado);
  }

  let pantalla = null;
  const mantenerPantalla = async () => {
    try {
      if (!pantalla && "wakeLock" in navigator && document.visibilityState === "visible") {
        pantalla = await navigator.wakeLock.request("screen");
        pantalla.addEventListener("release", () => { pantalla = null; });
      }
    } catch (e) { /* el navegador no lo permite: el reloj igual funciona */ }
  };
  const soltarPantalla = () => { if (pantalla) { pantalla.release(); pantalla = null; } };

  // Mientras se ve, la página deja espacio abajo para que el temporizador no tape lo último.
  const pagina = document.querySelector('[data-testid="stMainBlockContainer"]');
  const espacio = (visible) => { if (pagina) pagina.style.paddingBottom = visible ? "9rem" : ""; };

  const pintar = () => {
    const guardado = leer();  // lo guardado manda (una sola fuente de verdad, aunque haya dos montajes)
    if (guardado.token === estado.token) estado = guardado;
    if (estado.saltado) { caja.hidden = true; espacio(false); soltarPantalla(); return; }
    caja.hidden = false;
    espacio(true);
    const restante = Math.max(0, Math.ceil((estado.fin - Date.now()) / 1000));
    reloj.textContent = `${Math.floor(restante / 60)}:${String(restante % 60).padStart(2, "0")}`;
    barra.style.width = `${Math.min(100, 100 * (1 - restante / estado.total))}%`;
    if (restante > 0) {
      caja.classList.remove("listo");
      titulo.textContent = "⏱️ Descanso";
      mantenerPantalla();
    } else {
      caja.classList.add("listo");
      titulo.textContent = "🔨 ¡A la siguiente serie!";
      if (!estado.avisado) {
        estado.avisado = true; guardar(estado);
        if (Date.now() - estado.fin < 60000) {  // no avisar de un descanso que terminó hace rato
          if (navigator.vibrate) navigator.vibrate([400, 150, 400, 150, 400]);
        }
      }
      soltarPantalla();
    }
  };

  const ajustar = (segundos) => {
    estado.fin = Math.max(Date.now(), estado.fin + segundos * 1000);
    estado.total = Math.max(1, estado.total + segundos);
    if (estado.fin > Date.now()) estado.avisado = false;
    guardar(estado); pintar();
  };
  parentElement.querySelector(".menos").onclick = () => ajustar(-30);
  parentElement.querySelector(".mas").onclick = () => ajustar(30);
  parentElement.querySelector(".saltar").onclick = () => { estado.saltado = true; guardar(estado); pintar(); };

  const alVolver = () => { if (document.visibilityState === "visible") pintar(); };
  document.addEventListener("visibilitychange", alVolver);
  const intervalo = setInterval(pintar, 250);
  pintar();

  raiz.__limpiar = () => {
    clearInterval(intervalo);
    document.removeEventListener("visibilitychange", alVolver);
    soltarPantalla();
    raiz.__limpiar = null;
  };
  return raiz.__limpiar;
}
"""

# Se registra una sola vez (al importar el módulo), no en cada ejecución de la app.
_componente = st.components.v2.component("fornnido_descanso", html=HTML, css=CSS, js=JS)

SEGUNDOS_SI_FALTA = 90  # si el modo no trae el descanso en segundos


def mostrar_temporizador(token: str, segundos: int | None) -> None:
    """Muestra el temporizador. `token` distinto = cuenta nueva (uno por serie guardada)."""
    _componente(data={"token": token, "segundos": int(segundos or SEGUNDOS_SI_FALTA)}, key="descanso")
