// Fornnido v2 (Fase 4): por ahora solo comprueba que la lógica traducida funciona en el navegador.
// Las pantallas se construyen en el paso 5 del plan.
import { serie, sugerirProximaSesion } from "./logica/progresion";

const ejemplo = sugerirProximaSesion([[serie(60, 12, 2), serie(60, 12, 2), serie(60, 12, 2)]], {
  repMin: 6, repMax: 12, incrementoKg: 5,
});

const app = document.querySelector<HTMLDivElement>("#app");
if (app) {
  app.innerHTML = `
    <h1>🔨 Fornnido v2</h1>
    <p>En construcción (Fase 4). La lógica ya corre en TypeScript:</p>
    <p><strong>${ejemplo.accion}: ${ejemplo.pesoKg} kg</strong><br>${ejemplo.motivo}</p>`;
}
