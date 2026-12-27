// Tipos de equipo y de ejercicio, con el salto mínimo de peso de cada equipo (v1: configuracion.py).
// Al ser tipos cerrados, TypeScript marca error si se escribe mal un nombre (ej. "barra" en minúscula).
import { lbAKg } from "./unidades";

export type Equipo = "Barra" | "Mancuernas" | "Polea o máquina" | "Peso corporal + lastre";
export type TipoEjercicio = "compuesto" | "aislado";

export const INC_BARRA = 5; // discos de 5 kg + un par de 2,5 kg -> salto mínimo +5 kg
export const INC_MANCUERNA = lbAKg(5);
export const INC_POLEA_MAQUINA = lbAKg(10);
export const INC_LASTRE = 2.5;
