// Minúsculas, orden alfabético y fechas según el curso (curso.json).
// El alfabeto y las mayúsculas especiales del idioma objetivo salen de ahí: en turco, I → ı.

import type { Curso } from "./types";

/** Lo mínimo si falta curso.json: el turco desde español, como antes de haber cursos. */
export const CURSO_POR_DEFECTO: Curso = {
  formato: "language-academy/curso@1",
  id: "tr-es",
  nombre: "Turkish Academy",
  siglas: "TA",
  objetivo: { codigo: "tr", nombre: "turco", alfabeto: "abcçdefgğhıijklmnoöprsştuüvyz", minusculas: { I: "ı", İ: "i" }, equivalentes: { â: "a" } },
  origen: { codigo: "es", nombre: "español" },
  nivel: { inicio: "B1", meta: "C1" },
};

let curso: Curso = CURSO_POR_DEFECTO;
let collator: Intl.Collator | null = null;

export function fijarIdioma(c: Curso) {
  curso = c;
  collator = null;
}

function reemplazar(s: string, m?: Record<string, string>): string {
  for (const [k, v] of Object.entries(m ?? {})) s = s.split(k).join(v);
  return s;
}

/** Minúsculas del idioma objetivo. */
export function lower(s: string): string {
  return reemplazar(s, curso.objetivo.minusculas).toLocaleLowerCase(curso.objetivo.codigo);
}

/** Comparador en el orden alfabético del idioma objetivo (en turco: a, b, c, ç, d, …). */
export function comparar(a: string, b: string): number {
  const alfabeto = curso.objetivo.alfabeto;
  if (!alfabeto) {
    collator ??= new Intl.Collator(curso.objetivo.codigo);
    return collator.compare(a, b);
  }
  const ka = [...reemplazar(lower(a), curso.objetivo.equivalentes)];
  const kb = [...reemplazar(lower(b), curso.objetivo.equivalentes)];
  for (let i = 0; i < Math.min(ka.length, kb.length); i++) {
    const x = alfabeto.indexOf(ka[i]), y = alfabeto.indexOf(kb[i]);
    const d = (x < 0 ? 100 + ka[i].charCodeAt(0) : x) - (y < 0 ? 100 + kb[i].charCodeAt(0) : y);
    if (d) return d;
  }
  return ka.length - kb.length;
}

export function fechaCorta(iso?: string | null): string {
  if (!iso) return "";
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(y, m - 1, d).toLocaleDateString(curso.origen.codigo, { day: "numeric", month: "short" });
}
