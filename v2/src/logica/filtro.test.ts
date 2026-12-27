// Mismos casos que el filtro por día de v1/tests/test_configuracion.py.
import { describe, expect, test } from "vitest";
import { filtrarEjercicios } from "./configuracion";

const ej = (nombre: string, grupo: string | null) => ({ nombre, grupo });
const LISTA = [
  ej("Sentadilla", "legs"),
  ej("Remo", "pull"),
  ej("Crunch", "core"),
  ej("Banca", "push"),
  ej("Aperturas", "push"),
];
const nombres = (dia: string, lista = LISTA) => filtrarEjercicios([...lista], dia).map((e) => e.nombre);

describe("filtro por tipo de día", () => {
  test("upper: push, pull y core, en orden alfabético", () => {
    expect(nombres("Upper")).toEqual(["Aperturas", "Banca", "Crunch", "Remo"]);
  });
  test("lower: legs y core", () => expect(nombres("Lower")).toEqual(["Crunch", "Sentadilla"]));
  test.each(["Auxiliares", "Todos"])("%s muestra todo", (dia) => expect(nombres(dia)).toHaveLength(5));
  test("el orden ignora tildes", () => {
    const lista = [ej("Zancadas", "legs"), ej("Aducción", "legs"), ej("Abducción", "legs")];
    expect(nombres("Lower", lista)).toEqual(["Abducción", "Aducción", "Zancadas"]);
  });
  test("un ejercicio sin grupo solo aparece en Todos", () => {
    const lista = [...LISTA, ej("Raro", null)];
    expect(nombres("Upper", lista)).not.toContain("Raro");
    expect(nombres("Todos", lista)).toContain("Raro");
  });
});
