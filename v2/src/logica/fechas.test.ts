import { expect, test } from "vitest";
import { fechaParaMostrar } from "./fechas";

test("muestra la fecha con el año", () => expect(fechaParaMostrar("2026-12-27")).toBe("27/12/2026"));
