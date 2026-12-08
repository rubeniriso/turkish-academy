// Transformación con huecos: «Çantam [kapıda] duruyor.» → frase fija con un hueco
// donde va la palabra que cambia. Lo que se guarda y se exporta es la frase entera,
// así que la corrección compara con `respuesta` como siempre.

export interface Huecos {
  /** Trozos fijos; siempre uno más que pistas. */
  fijos: string[];
  /** Forma de partida de cada hueco, que se enseña de pista. */
  pistas: string[];
}

export function partir(frase: string): Huecos {
  const fijos: string[] = [];
  const pistas: string[] = [];
  let resto = frase;
  for (let m = resto.match(/\[([^\]]*)\]/); m; m = resto.match(/\[([^\]]*)\]/)) {
    fijos.push(resto.slice(0, m.index));
    pistas.push(m[1]);
    resto = resto.slice(m.index! + m[0].length);
  }
  fijos.push(resto);
  return { fijos, pistas };
}

/** Frase entera a partir de lo escrito en los huecos; vacía si no hay nada escrito. */
export function componer(h: Huecos, valores: string[]): string {
  if (valores.every((v) => !v.trim())) return "";
  return h.fijos.map((f, i) => f + (i < h.pistas.length ? (valores[i] ?? "").trim() : "")).join("");
}

const escapar = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/** Lo escrito en cada hueco a partir de la frase guardada, o null si no encaja (respuesta antigua). */
export function extraer(h: Huecos, guardada: string | undefined): string[] | null {
  if (!guardada) return h.pistas.map(() => "");
  const re = new RegExp("^" + h.fijos.map(escapar).join("(.*?)") + "$", "s");
  const m = guardada.match(re);
  return m ? m.slice(1) : null;
}
