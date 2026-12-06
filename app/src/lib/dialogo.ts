import type { TemaDialogo } from "./types";

/** Un tema se abre desde medio hacia arriba. Desconocido y difícil se ven y no se abren. */
export function seAbre(nivel: string | undefined, escala: string[]): boolean {
  const medio = escala.indexOf("medio");
  const i = escala.indexOf(nivel ?? "");
  return medio >= 0 && i >= medio;
}

export function nivelDe(punto: string, puntos: Record<string, string> | undefined): string | undefined {
  return puntos?.[punto];
}

export interface TemaVivo extends TemaDialogo {
  nivel?: string;
  abierto: boolean;
  foco: boolean;
}

export function temasVivos(
  temas: TemaDialogo[],
  puntos: Record<string, string> | undefined,
  escala: string[],
  focoDrill: string | undefined,
): TemaVivo[] {
  return temas.map((t) => {
    const nivel = nivelDe(t.punto, puntos);
    return { ...t, nivel, abierto: seAbre(nivel, escala), foco: t.punto === focoDrill };
  });
}
