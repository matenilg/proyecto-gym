"""Selector de ejercicio propio: un desplegable que se puede buscar ignorando tildes («nordico» halla «nórdico»).

El desplegable de Streamlit (st.selectbox) busca con tildes y eso no se puede cambiar. Este es un componente
(st.components.v2, el mismo sistema del temporizador; no es una librería nueva):

- Muestra el ejercicio elegido. Al tocarlo se abre un buscador y la lista, que se filtra mientras escribes.
- Al tocar un ejercicio, el componente avisa a Python (setTriggerValue) y la app se vuelve a dibujar con él.
- La búsqueda ocurre en el teléfono (JavaScript): no hace esperar a Python con cada letra.
"""

import streamlit as st

HTML = """
<div class="selector">
  <div class="etiqueta">Ejercicio</div>
  <button class="actual" type="button" aria-haspopup="listbox"><span class="nombre"></span><span>▾</span></button>
  <div class="panel" hidden>
    <input class="buscar" type="search" placeholder="🔎 Buscar (ej. curl nordico)" aria-label="Buscar ejercicio"
           autocomplete="off" />
    <ul class="lista" role="listbox" aria-label="Ejercicios"></ul>
    <p class="vacio" hidden>Ningún ejercicio coincide.</p>
  </div>
</div>
"""

# Colores de la paleta de Fornnido (.streamlit/config.toml).
CSS = """
.selector { font-family: inherit; color: #F3E7DB; }
.etiqueta { font-size: 0.875rem; margin-bottom: 0.25rem; }
.actual { width: 100%; display: flex; justify-content: space-between; align-items: center; gap: 0.5rem;
          box-sizing: border-box; padding: 0.55rem 0.75rem; border: 1px solid #4A3426; border-radius: 0.5rem;
          background: #2A1D17; color: inherit; font: inherit; font-size: 1rem; text-align: left; cursor: pointer; }
.panel { margin-top: 0.35rem; border: 1px solid #4A3426; border-radius: 0.5rem; background: #2A1D17;
         padding: 0.5rem; }
.buscar { width: 100%; box-sizing: border-box; padding: 0.5rem 0.6rem; border: 1px solid #E8590C;
          border-radius: 0.4rem; background: #1C1410; color: inherit; font: inherit; font-size: 1rem; }
.lista { list-style: none; margin: 0.4rem 0 0; padding: 0; max-height: 18rem; overflow-y: auto; }
.lista li { padding: 0.6rem 0.5rem; border-radius: 0.35rem; cursor: pointer; }
.lista li[aria-selected="true"] { color: #F2A65A; font-weight: 600; }
.lista li:active, .lista li:hover { background: #3A2817; }
.vacio { margin: 0.5rem 0 0; color: #B8A595; }
"""

JS = """
// Igual que normalizar() de importar_notas.py: sin tildes, sin mayúsculas, solo letras y números.
const normalizar = (texto) => texto.normalize("NFKD").replace(/[^\\x00-\\x7F]/g, "").toLowerCase()
  .replace(/[^a-z0-9]/g, "");

export default function (component) {
  const { parentElement, data, setTriggerValue } = component;
  const $ = (selector) => parentElement.querySelector(selector);
  const actual = $(".actual"), panel = $(".panel"), buscar = $(".buscar"), lista = $(".lista"), vacio = $(".vacio");
  const elegido = data.opciones.find((o) => o.id === data.elegido);
  $(".nombre").textContent = elegido ? elegido.nombre : "—";

  const pintar = () => {
    const buscado = normalizar(buscar.value);
    const visibles = data.opciones.filter((o) => normalizar(o.nombre).includes(buscado));
    lista.replaceChildren(...visibles.map((o) => {
      const fila = document.createElement("li");
      fila.role = "option";
      fila.textContent = o.nombre;  // textContent (no innerHTML): el nombre nunca se interpreta como HTML
      fila.setAttribute("aria-selected", String(o.id === data.elegido));
      fila.onclick = () => { cerrar(); if (o.id !== data.elegido) setTriggerValue("elegido", o.id); };
      return fila;
    }));
    vacio.hidden = visibles.length > 0;
  };
  const abrir = () => { panel.hidden = false; buscar.value = ""; pintar(); buscar.focus(); };
  const cerrar = () => { panel.hidden = true; };
  actual.onclick = () => (panel.hidden ? abrir() : cerrar());
  buscar.oninput = pintar;
  buscar.onkeydown = (e) => {
    if (e.key === "Escape") cerrar();
    if (e.key === "Enter") lista.querySelector("li")?.click();  // Enter elige el primero
  };
}
"""

# Se registra una sola vez (al importar el módulo), no en cada ejecución de la app.
_componente = st.components.v2.component("fornnido_selector", html=HTML, css=CSS, js=JS)


def selector_ejercicio(opciones: list[dict], clave: str) -> int:
    """Muestra el selector y devuelve el id elegido.

    `opciones`: [{"id": ..., "nombre": ...}] en el orden en que se muestran. El elegido vive en
    st.session_state[clave]; si no está entre las opciones (p. ej. el filtro del día lo escondió), parte en el primero.
    """
    ids = [o["id"] for o in opciones]
    if st.session_state.get(clave) not in ids:
        st.session_state[clave] = ids[0]

    def al_elegir():  # corre antes de volver a dibujar: así la pantalla ya muestra el ejercicio nuevo
        nuevo = st.session_state[f"{clave}_componente"].elegido
        if nuevo in ids:
            st.session_state[clave] = nuevo

    _componente(data={"opciones": opciones, "elegido": st.session_state[clave]}, key=f"{clave}_componente",
                on_elegido_change=al_elegir)
    return st.session_state[clave]
