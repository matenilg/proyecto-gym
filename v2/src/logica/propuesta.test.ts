// Mismos casos que v1/tests/test_nuevo_ejercicio.py (video, línea para configuracion.py y propuesta).
import { describe, expect, test } from "vitest";
import type { Equipo } from "./equipo";
import { armarEjercicio } from "./nuevoEjercicio";
import {
  lineaConfiguracion,
  lineaVideo,
  normalizarVideo,
  type Propuesta,
  REPOSITORIO,
  urlPropuesta,
} from "./propuesta";
import { lbAKg } from "./unidades";

const VIDEO = "https://www.youtube.com/watch?v=pLWGR3sMz2c";
const arnold = (equipo: Equipo = "Mancuernas", cambios: Partial<Propuesta> = {}): Propuesta => ({
  ...armarEjercicio("Press Arnold", "push", "compuesto", equipo, 2, 8, 12),
  video: VIDEO,
  ...cambios,
});

describe("video", () => {
  test.each([
    VIDEO,
    "https://youtu.be/pLWGR3sMz2c?si=AbCdEf123",
    "https://m.youtube.com/watch?feature=share&v=pLWGR3sMz2c",
    "https://youtube.com/shorts/pLWGR3sMz2c",
    "  https://youtu.be/pLWGR3sMz2c  ",
  ])("normaliza %s", (texto) => expect(normalizarVideo(texto)).toBe(VIDEO));
  test("vacío es null (es opcional)", () => expect(normalizarVideo("  ")).toBeNull());
  test("un link de búsqueda se acepta", () => {
    expect(normalizarVideo("https://m.youtube.com/results?search_query=remo+t%C3%A9cnica")).toBe(
      "https://www.youtube.com/results?search_query=remo+t%C3%A9cnica",
    );
  });
  test.each(["https://example.com/video", "https://www.youtube.com/feed/trending", "hola"])("rechaza %s", (texto) =>
    expect(() => normalizarVideo(texto)).toThrow("link de YouTube"),
  );
});

describe("línea para configuracion.py", () => {
  test("usa la constante del equipo, con el estilo del archivo", () => {
    expect(lineaConfiguracion(arnold())).toBe(
      '    {"nombre": "Press Arnold", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_MANCUERNA,\n' +
        '     "unidad_ingreso": "lb", "mancuernas": 2, "tipo": "compuesto", "grupo": "push"},',
    );
    expect(lineaConfiguracion(arnold("Polea o máquina"))).toContain('"incremento_kg": INC_POLEA_MAQUINA,');
  });
  test("con lastre suma el peso corporal", () => {
    const linea = lineaConfiguracion(arnold("Peso corporal + lastre"));
    expect(linea).toContain("INC_LASTRE");
    expect(linea).toContain('"grupo": "push",\n     "suma_peso_corporal": True},');
  });
  test("un salto ajustado se escribe legible", () => {
    expect(lineaConfiguracion(arnold("Polea o máquina", { incrementoKg: lbAKg(7.5) }))).toContain("lb_a_kg(7.5)");
    expect(lineaConfiguracion(arnold("Barra", { incrementoKg: 2.5 }))).toContain('"incremento_kg": 2.5,'); // no INC_LASTRE
  });
  test("comillas y barras en el nombre no rompen la línea", () => {
    expect(lineaConfiguracion(arnold("Barra", { nombre: 'Press "A" \\ B' }))).toContain(
      '"nombre": "Press \\"A\\" \\\\ B"',
    );
    expect(lineaVideo('Press "A"', VIDEO)).toBe(`    "Press \\"A\\"": "${VIDEO}",`);
    expect(lineaVideo("Remo", null)).toBe("    # (sin video para Remo)");
  });
});

test("la propuesta abre un issue con los datos", () => {
  const url = new URL(urlPropuesta(arnold()));
  expect(url.origin + url.pathname).toBe(`${REPOSITORIO}/issues/new`);
  expect(url.searchParams.get("title")).toBe("Nuevo ejercicio: Press Arnold");
  const cuerpo = url.searchParams.get("body");
  expect(cuerpo).toContain("- Grupo: Push (empuje)\n- Rango: 8–12 reps · compuesto");
  expect(cuerpo).toContain(lineaConfiguracion(arnold()));
  expect(cuerpo).toContain(lineaVideo("Press Arnold", VIDEO));
});
