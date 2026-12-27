// Tipos de equipo y de ejercicio, con el salto mínimo de peso de cada equipo (v1: configuracion.py).
// Al ser tipos cerrados, TypeScript marca error si se escribe mal un nombre (ej. "barra" en minúscula).
import { lbAKg, type Unidad } from "./unidades";

export type Equipo = "Barra" | "Mancuernas" | "Polea o máquina" | "Peso corporal + lastre";
export type TipoEjercicio = "compuesto" | "aislado";

export const INC_BARRA = 5; // discos de 5 kg + un par de 2,5 kg -> salto mínimo +5 kg
export const INC_MANCUERNA = lbAKg(5);
export const INC_POLEA_MAQUINA = lbAKg(10);
export const INC_LASTRE = 2.5;

export type Grupo = "push" | "pull" | "legs" | "core";

/** Nombre para mostrar de cada grupo. */
export const GRUPOS: Record<Grupo, string> = {
  push: "Push (empuje)",
  pull: "Pull (tirón)",
  legs: "Legs (piernas)",
  core: "Core",
};

/** Cómo se registra cada equipo: salto mínimo, unidad en que se ingresa y si suma el peso corporal. */
export const EQUIPOS: Record<Equipo, { incrementoKg: number; unidadIngreso: Unidad; sumaPesoCorporal: boolean }> = {
  Barra: { incrementoKg: INC_BARRA, unidadIngreso: "kg", sumaPesoCorporal: false },
  Mancuernas: { incrementoKg: INC_MANCUERNA, unidadIngreso: "lb", sumaPesoCorporal: false },
  "Polea o máquina": { incrementoKg: INC_POLEA_MAQUINA, unidadIngreso: "lb", sumaPesoCorporal: false },
  "Peso corporal + lastre": { incrementoKg: INC_LASTRE, unidadIngreso: "kg", sumaPesoCorporal: true },
};
