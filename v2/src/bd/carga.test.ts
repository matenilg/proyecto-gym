// Mismos casos que la carga en v1/tests/test_configuracion.py, test_base_ejercicios.py y test_importar_notas.py.
import { afterEach, beforeEach, describe, expect, test } from "vitest";
import { BASE, disponibles } from "../logica/baseEjercicios";
import { EJERCICIOS, MODOS } from "../logica/configuracion";
import { GRUPOS } from "../logica/equipo";
import { interpretar } from "../logica/importarNotas";
import { armarEjercicio } from "../logica/nuevoEjercicio";
import { serie } from "../logica/progresion";
import { clave } from "../logica/textos";
import * as bd from "./bd";
import { cargarBase, cargarConfiguracion, importar } from "./carga";
import { baseVacia } from "./enMemoria";

let con: bd.BD;
beforeEach(() => {
  con = baseVacia();
  cargarConfiguracion(con);
});
afterEach(() => con.close());

const contar = (tabla: string) => con.selectValue(`SELECT COUNT(*) FROM ${tabla}`);
const fila = (nombre: string) => bd.listarEjercicios(con).find((e) => e.nombre === nombre);
const banca = () => bd.idDeEjercicio(con, "Press de banca") ?? -1;

describe("tu configuración", () => {
  test("carga los dos modos y los 38 ejercicios", () => {
    expect(bd.listarModos(con)).toEqual(["hipertrofia", "fuerza"]);
    expect(bd.listarEjercicios(con).filter((e) => !e.deBase)).toHaveLength(38);
  });
  test("cargar dos veces no duplica", () => {
    const antes = contar("ejercicios");
    cargarConfiguracion(con);
    expect(contar("ejercicios")).toBe(antes);
  });
  test("recargar actualiza un cambio y conserva el id", () => {
    const idAntes = banca();
    // Simula cambiarse de gym: la banca ahora sube de 2,5 kg.
    const [primero, ...resto] = EJERCICIOS;
    if (!primero) throw new Error("sin ejercicios");
    cargarConfiguracion(con, { modos: [], ejercicios: [{ ...primero, incrementoKg: 2.5 }, ...resto] });
    expect(banca()).toBe(idAntes); // mismo id: el historial se conserva
    expect(bd.configDeEjercicio(con, idAntes).incrementoKg).toBe(2.5);
  });
  test("recargar no pisa la unidad, el salto ni el modo elegidos en la app", () => {
    bd.cambiarUnidad(con, banca(), "lb");
    bd.cambiarIncremento(con, banca(), 2.5);
    bd.cambiarModo(con, banca(), "fuerza");
    cargarConfiguracion(con); // pasa cada vez que se abre la app
    expect(fila("Press de banca")).toMatchObject({ unidadIngreso: "lb", incrementoKg: 2.5, modo: "fuerza" });
  });
  test("los 8 iniciales mantienen su id", () => {
    // Las bases ya creadas en la v1 tienen estos ids: cambiar el orden los desordenaría.
    const iniciales = [
      "Press de banca",
      "Pull over",
      "Remo",
      "Pull-up",
      "Elevaciones laterales",
      "Curl bayesiano",
      "Sentadilla búlgara",
      "Extensión de cuádriceps",
    ];
    expect(iniciales.map((n) => bd.idDeEjercicio(con, n))).toEqual([1, 2, 3, 4, 5, 6, 7, 8]);
  });
  test("el grupo y el video llegan a la base", () => {
    expect(fila("Press de banca")?.grupo).toBe("push");
    expect(fila("Press de banca")?.video).toBe(EJERCICIOS[0]?.video);
  });
  test("de tus 38, solo pull-up y fondos suman peso corporal", () => {
    const conPc = bd.listarEjercicios(con).filter((e) => e.sumaPesoCorporal && !e.deBase);
    expect(conPc.map((e) => e.nombre)).toEqual(["Pull-up", "Fondos en paralelas"]);
  });
  test("parten en hipertrofia, con su rango y descanso en segundos", () => {
    expect(bd.parametrosDelModo(con, banca())).toMatchObject({ modo: "hipertrofia", descansoSeg: 180 });
    expect(bd.configDeEjercicio(con, banca()).repMax).toBe(10); // su rango de configuración (6–10)
    const curl = bd.idDeEjercicio(con, "Curl bayesiano") ?? -1;
    expect(bd.parametrosDelModo(con, curl).descansoSeg).toBe(120); // 2 min en aislados
  });
  test("cambiar a fuerza usa el rango y descanso de fuerza", () => {
    bd.cambiarModo(con, banca(), "fuerza");
    expect(bd.configDeEjercicio(con, banca())).toMatchObject({ repMin: 3, repMax: 6 });
    expect(bd.parametrosDelModo(con, banca())).toMatchObject({ modo: "fuerza", descansoSeg: 180 });
    expect(fila("Press de banca")).toMatchObject({ repMin: 3, repMax: 6, modo: "fuerza" });
  });
});

describe("la base grande", () => {
  test("carga toda la base junto a tus 38, sin repetidos", () => {
    const nombres = bd.listarEjercicios(con).map((e) => e.nombre);
    const deLaBase = disponibles(
      EJERCICIOS.map((e) => e.nombre),
      BASE,
    );
    expect(nombres).toHaveLength(38 + deLaBase.length);
    expect(new Set(nombres.map(clave)).size).toBe(nombres.length);
  });
  test("los de la base tienen las mismas categorías que los tuyos", () => {
    for (const e of bd.listarEjercicios(con)) {
      expect(e.grupo !== null && e.grupo in GRUPOS).toBe(true);
      expect(["kg", "lb"]).toContain(e.unidadIngreso);
      expect([0, 1, 2]).toContain(e.mancuernas);
      expect(e.video === null || e.video.startsWith("https://www.youtube.com/")).toBe(true);
      expect(e.provisional).toBe(false); // no hay que «aceptarlos»: vienen de una base revisada
    }
  });
  test("volver a cargar no hace nada si la base no cambió", () => {
    expect(cargarBase(con, bd.idDelModo(con, "hipertrofia") ?? -1)).toBe(0);
  });
  test("una base nueva agrega solo lo que falta, sin pisar tus ajustes", () => {
    const curl = bd.idDeEjercicio(con, "Curl martillo") ?? -1;
    bd.cambiarUnidad(con, curl, "kg"); // ajuste tuyo en la app
    const extra = {
      nombre: "Ejercicio inventado",
      nombreEn: "x",
      musculo: "pecho",
      grupo: "push",
      tipo: "aislado",
      equipo: "Polea o máquina",
      mancuernas: 0,
    } as const;
    expect(cargarBase(con, bd.idDelModo(con, "hipertrofia") ?? -1, [...BASE, extra], "otra")).toBe(1);
    expect(bd.listarEjercicios(con).find((e) => e.id === curl)?.unidadIngreso).toBe("kg");
  });
  test("una base nueva borra lo que salió, con sus series, y nunca lo tuyo ni los provisionales", () => {
    const modoId = bd.idDelModo(con, "hipertrofia") ?? -1;
    const sale = {
      nombre: "Curl Zottman",
      nombreEn: "Zottman Curl",
      musculo: "bíceps",
      grupo: "pull",
      tipo: "aislado",
      equipo: "Mancuernas",
      mancuernas: 2,
    } as const;
    cargarBase(con, modoId, [...BASE, sale], "con Zottman");
    const zottman = bd.idDeEjercicio(con, "Curl Zottman") ?? -1;
    const provisional = bd.guardarEjercicio(con, {
      ...armarEjercicio("Curl Zottman inventado", "pull", "aislado", "Mancuernas", 2, 10, 12),
      modoId,
      provisional: true,
    });
    const sesion = bd.crearSesion(con, "2026-12-20");
    for (const id of [zottman, banca(), provisional]) bd.registrarSerie(con, sesion, id, 20, 10, 2);

    cargarBase(con, modoId, BASE, "limpia"); // Zottman salió de la base

    expect(bd.idDeEjercicio(con, "Curl Zottman")).toBeNull();
    expect(contar("series")).toBe(2); // banca y el provisional siguen
    expect(bd.idDeEjercicio(con, "Curl Zottman inventado")).toBe(provisional);
  });
});

describe("ejercicios renombrados", () => {
  test("una base guardada con el nombre viejo queda con el nuevo, el mismo id y sin el viejo sobrando", () => {
    const viejo = baseVacia();
    const conNombreViejo = EJERCICIOS.map((e) =>
      e.nombre === "Reverse fly en máquina" ? { ...e, nombre: "Pájaros en máquina" } : e,
    );
    cargarConfiguracion(viejo, { modos: MODOS, ejercicios: conNombreViejo });
    const id = bd.idDeEjercicio(viejo, "Pájaros en máquina");
    expect(id).not.toBeNull();
    cargarConfiguracion(viejo); // la versión nueva de la app
    expect(bd.idDeEjercicio(viejo, "Reverse fly en máquina")).toBe(id);
    expect(bd.idDeEjercicio(viejo, "Pájaros en máquina")).toBeNull();
    expect(bd.listarEjercicios(viejo).filter((e) => !e.deBase)).toHaveLength(38);
    viejo.close();
  });
});

describe("importar desde las notas", () => {
  test("guarda y no duplica", () => {
    const { registros } = interpretar("22/12\nBanca 60x10, 60x9\nRemo 60x8", bd.listarEjercicios(con), "2026-12-26");
    expect(importar(con, registros)).toEqual({ importados: 2, omitidos: 0 });
    expect(bd.historialDeEjercicio(con, banca())).toEqual([[serie(60, 10, 2), serie(60, 9, 2)]]);
    // Pegar la misma nota otra vez no duplica.
    expect(importar(con, registros)).toEqual({ importados: 0, omitidos: 2 });
    expect(bd.historialDeEjercicio(con, banca())[0]).toHaveLength(2);
  });
});
