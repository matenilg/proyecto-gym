// Mismos casos que v1/tests/test_base_ejercicios.py (la parte pura; cargarla en la base de datos va en el paso 4).
import { describe, expect, test } from "vitest";
import { BASE, comoEjercicio, disponibles, RANGO_SUGERIDO, VERSION, videoDe } from "./baseEjercicios";
import { EJERCICIOS, GRUPOS_POR_DIA, MODOS } from "./configuracion";
import { EQUIPOS, GRUPOS } from "./equipo";
import { armarEjercicio, equipoDe, validar } from "./nuevoEjercicio";
import { clave } from "./textos";

describe("la base", () => {
  test("es grande y sin nombres repetidos", () => {
    expect(BASE).toHaveLength(64); // la lista revisada (QUEDAN en v1/herramientas/generar_base_ejercicios.py)
    expect(BASE.some((e) => e.nombre.includes("("))).toBe(false);
    expect(new Set(BASE.map((e) => clave(e.nombre))).size).toBe(BASE.length);
    expect(VERSION).toMatch(/^[0-9a-f]{12}$/);
  });
  test("cada ejercicio cumple los tipos declarados", () => {
    // El JSON no trae tipos: esto confirma que equipo, grupo y tipo son de los valores permitidos.
    const malos = BASE.filter(
      (e) =>
        !(e.equipo in EQUIPOS) ||
        !(e.grupo in GRUPOS) ||
        !(e.tipo in RANGO_SUGERIDO) ||
        ![0, 1, 2].includes(e.mancuernas),
    );
    expect(malos.map((e) => e.nombreEn)).toEqual([]);
  });
  test("cada ejercicio de la base se puede agregar", () => {
    // Todo ejercicio de la base pasa por el mismo camino que uno escrito a mano.
    const malos = BASE.filter((e) => {
      const [repMin, repMax] = RANGO_SUGERIDO[e.tipo];
      const nuevo = armarEjercicio(e.nombre, e.grupo, e.tipo, e.equipo, e.mancuernas || 2, repMin, repMax);
      return validar(nuevo, [], [6, 12]).length > 0;
    });
    expect(malos.map((e) => e.nombreEn)).toEqual([]);
  });
  test("no ofrece los que ya tienes", () => {
    expect(disponibles(["FACE PULL"], [{ nombre: "Face pull" }, { nombre: "Remo sentado en polea" }])).toEqual([
      { nombre: "Remo sentado en polea" },
    ]);
  });
  test("ninguno choca con tus 38 salvo los que filtra disponibles", () => {
    const tuyos = new Set(EJERCICIOS.map((e) => clave(e.nombre)));
    const quedan = disponibles(
      EJERCICIOS.map((e) => e.nombre),
      BASE,
    );
    expect(quedan.some((e) => tuyos.has(clave(e.nombre)))).toBe(false);
  });
  test("el video es una búsqueda de YouTube", () => {
    expect(videoDe("Curl martillo")).toBe("https://www.youtube.com/results?search_query=Curl+martillo+t%C3%A9cnica");
    // Igual que quote_plus de Python con paréntesis y barras.
    expect(videoDe("Abdominal completo (sit-up)")).toBe(
      "https://www.youtube.com/results?search_query=Abdominal+completo+%28sit-up%29+t%C3%A9cnica",
    );
  });
  test("comoEjercicio usa el equipo para el salto y la unidad", () => {
    const polea = BASE.find((e) => e.equipo === "Polea o máquina");
    expect(polea && comoEjercicio(polea).unidadIngreso).toBe("lb");
  });
});

describe("tu configuración (JSON exportado de la v1)", () => {
  test("dos modos y 38 ejercicios", () => {
    expect(MODOS.map((m) => m.nombre)).toEqual(["hipertrofia", "fuerza"]);
    expect(EJERCICIOS).toHaveLength(38);
  });
  test("cada ejercicio es coherente con su equipo", () => {
    for (const e of EJERCICIOS) {
      expect(e.grupo in GRUPOS, e.nombre).toBe(true);
      expect(e.unidadIngreso).toBe(EQUIPOS[equipoDe(e)].unidadIngreso);
    }
  });
  test("solo pull-up y fondos suman el peso corporal", () => {
    expect(EJERCICIOS.filter((e) => e.sumaPesoCorporal).map((e) => e.nombre)).toEqual([
      "Pull-up",
      "Fondos en paralelas",
    ]);
  });
  test("los grupos por día", () => {
    expect(GRUPOS_POR_DIA.Lower).toEqual(["core", "legs"]);
    expect(GRUPOS_POR_DIA.Todos).toBeNull();
  });
});
