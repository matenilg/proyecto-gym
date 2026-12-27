// Punto de entrada: monta la pantalla principal (App.svelte) en <div id="app">.
import { mount } from "svelte";
import "./estilos.css";
import App from "./App.svelte";

const destino = document.getElementById("app");
if (!destino) throw new Error('Falta <div id="app"> en index.html');
export default mount(App, { target: destino });
