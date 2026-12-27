"""Temporizador de descanso (Fase 3): parte solo al guardar una serie.

El reloj corre en JavaScript dentro de la página (componente v2 de Streamlit, sin iframe), no en Python:
si Python tuviera que redibujar la pantalla cada segundo, la app se pondría lenta en el teléfono.

- La hora de término se guarda en el teléfono (localStorage): recargar la pantalla no reinicia la cuenta.
- Mientras corre, la pantalla no se apaga (Wake Lock): si se apagara, Android pausaría el aviso.
- Al llegar a 0: vibra y suena 3 pitidos (si el teléfono no está en silencio).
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
.descanso { border: 1px solid #4A3426; border-radius: 0.5rem; padding: 0.6rem 0.8rem;
            background: #2A1D17; color: #F3E7DB; font-family: inherit; }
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

function pitidos() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    [0, 0.35, 0.7].forEach((t) => {
      const osc = ctx.createOscillator(), vol = ctx.createGain();
      osc.frequency.value = 880;
      osc.connect(vol); vol.connect(ctx.destination);
      vol.gain.setValueAtTime(0.3, ctx.currentTime + t);
      vol.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + t + 0.3);
      osc.start(ctx.currentTime + t); osc.stop(ctx.currentTime + t + 0.3);
    });
    setTimeout(() => ctx.close(), 1500);
  } catch (e) { /* sin sonido: queda la vibración */ }
}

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

  const pintar = () => {
    const guardado = leer();  // lo guardado manda (una sola fuente de verdad, aunque haya dos montajes)
    if (guardado.token === estado.token) estado = guardado;
    if (estado.saltado) { caja.hidden = true; soltarPantalla(); return; }
    caja.hidden = false;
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
          pitidos();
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
