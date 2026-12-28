// Cálculos de los gráficos de línea: qué rango mostrar, qué rotular y dónde va cada punto.
// Lógica pura, sin interfaz (dibuja componentes/Grafico.svelte). Mismas reglas que v1/graficos.py.
import { redondear } from "./unidades";

/** Un dato del gráfico: fecha "AAAA-MM-DD" y valor ya en la unidad que se muestra. */
export type Punto = { fecha: string; valor: number };

/**
 * Mínimo y máximo del eje Y, con un margen para que la línea no toque los bordes. No parte en 0:
 * así un cambio de 80 a 82 se nota. Si todos los valores son iguales, el margen se calcula sobre
 * el valor, para que la línea quede al medio.
 */
export function rangoEje(valores: number[]): [minimo: number, maximo: number] {
  const minimo = Math.min(...valores);
  const maximo = Math.max(...valores);
  const margen = (maximo - minimo) * 0.15 || Math.max(Math.abs(maximo) * 0.05, 1);
  return [minimo - margen, maximo + margen];
}

/** Hasta `maximo` elementos, repartidos del primero al último (las fechas que se rotulan en el eje). */
export function fechasDelEje(fechas: string[], maximo = 4): string[] {
  const ordenadas = [...new Set(fechas)].sort(); // las fechas ISO se ordenan bien como texto
  if (ordenadas.length <= maximo) return ordenadas;
  const paso = (ordenadas.length - 1) / (maximo - 1);
  return Array.from({ length: maximo }, (_, i) => ordenadas[redondear(i * paso)] as string);
}

/**
 * Valores «redondos» dentro del rango para las líneas horizontales: saltos de 1, 2, 2,5 o 5
 * (por 10, 100...). soloEnteros: para repeticiones, donde 20,5 no existe.
 */
export function marcasDelEje(minimo: number, maximo: number, soloEnteros = false, cantidad = 4): number[] {
  const ideal = (maximo - minimo) / cantidad;
  const potencia = 10 ** Math.floor(Math.log10(ideal));
  const saltos = [1, 2, 2.5, 5, 10].map((n) => n * potencia);
  let salto = saltos.find((s) => s >= ideal && (!soloEnteros || Number.isInteger(s))) ?? 10 * potencia;
  if (soloEnteros) salto = Math.max(1, salto);
  const marcas: number[] = [];
  // Se multiplica en vez de ir sumando: sumar decimales acumula error (0.1 + 0.2 = 0.30000000000000004).
  for (let n = Math.ceil(minimo / salto); n * salto <= maximo; n++) marcas.push(redondear(n * salto, 4));
  return marcas;
}

export type Medidas = {
  ancho: number;
  alto: number;
  izquierda: number;
  derecha: number;
  arriba: number;
  abajo: number;
};
export type PuntoUbicado = Punto & { x: number; y: number };
export type GraficoArmado = {
  puntos: PuntoUbicado[];
  marcasY: { valor: number; y: number }[];
  fechasX: { fecha: string; x: number }[];
};

const SEPARACION_FECHAS = 44; // píxeles: lo que ocupa «26/12» más un respiro

const aDias = (fecha: string) => Date.parse(fecha) / 86_400_000;

/**
 * Convierte los datos en posiciones en píxeles. En X la distancia es proporcional al tiempo: dos semanas
 * sin entrenar se ven como un espacio. En SVG la Y crece hacia ABAJO, por eso se resta.
 */
export function armarGrafico(datos: Punto[], medidas: Medidas, soloEnteros = false): GraficoArmado {
  if (datos.length === 0) return { puntos: [], marcasY: [], fechasX: [] };
  const { ancho, alto, izquierda, derecha, arriba, abajo } = medidas;
  const ordenados = [...datos].sort((a, b) => (a.fecha < b.fecha ? -1 : 1));
  const primero = aDias((ordenados[0] as Punto).fecha);
  const dias = aDias((ordenados.at(-1) as Punto).fecha) - primero;
  const [minimo, maximo] = rangoEje(ordenados.map((p) => p.valor));

  const anchoUtil = Math.max(ancho - izquierda - derecha, 0);
  const xDe = (fecha: string) => izquierda + (dias === 0 ? 0.5 : (aDias(fecha) - primero) / dias) * anchoUtil;
  const yDe = (valor: number) => alto - abajo - ((valor - minimo) / (maximo - minimo)) * (alto - arriba - abajo);

  // De la última a la primera: si dos rótulos chocan, se queda el más reciente.
  const fechasX: { fecha: string; x: number }[] = [];
  for (const fecha of fechasDelEje(ordenados.map((p) => p.fecha)).reverse()) {
    const x = xDe(fecha);
    const siguiente = fechasX[0];
    if (!siguiente || siguiente.x - x >= SEPARACION_FECHAS) fechasX.unshift({ fecha, x });
  }
  return {
    puntos: ordenados.map((p) => ({ ...p, x: xDe(p.fecha), y: yDe(p.valor) })),
    marcasY: marcasDelEje(minimo, maximo, soloEnteros).map((valor) => ({ valor, y: yDe(valor) })),
    fechasX,
  };
}

/** Índice del punto más cercano en horizontal: no hay que achuntarle justo con el dedo. */
export function puntoMasCercano(puntos: { x: number }[], x: number): number {
  let mejor = 0;
  puntos.forEach((p, i) => {
    if (Math.abs(p.x - x) < Math.abs((puntos[mejor] as { x: number }).x - x)) mejor = i;
  });
  return mejor;
}
