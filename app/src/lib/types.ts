// Tipos de docs/formato-json.md y docs/dia.schema.json.

export interface Token {
  t: string;
  lema?: string;
  es?: string;
  gram?: string;
  vocab?: true;
}

export type Bloque =
  | { tipo: "parrafo"; tokens: Token[]; es?: string }
  | { tipo: "imagen"; src: string; alt?: string; pie?: string; pie_tokens?: Token[] };

export interface Item {
  id: string;
  enunciado: string;
  tipo: string;
  raiz?: string;
  opciones?: string[];
  max?: number;
}

export interface BloqueEjercicios {
  bloque: string;
  titulo: string;
  instruccion?: string;
  items: Item[];
}

export interface Dia {
  formato: string;
  dia: number;
  fecha?: string;
  titulo: string;
  foco: string;
  tipo?: string;
  tematica?: string;
  nivel_cefr?: string;
  frases?: number;
  intro_es: string[];
  guia?: string[];
  historia: Bloque[];
  vocabulario: { lema: string; es: string }[];
  ejercicios: BloqueEjercicios[];
}

export interface DiaResumen {
  dia: number;
  titulo: string;
  fecha?: string | null;
  foco?: string | null;
  tipo?: string | null;
  tematica?: string | null;
  frases?: number | null;
  portada?: string | null;
}

export interface Progreso {
  progreso: { escala: string[]; puntos: Record<string, string> } | null;
  fallos: Record<string, number> | null;
  estado: {
    frases_escritas: number;
    frases_meta: number;
    foco_drill: string;
    focos_restantes: string[];
  } | null;
}

export interface Tema {
  id: string;
  titulo: string;
  categoria: string;
  orden: number;
  nivel?: string | null;
  estado?: string | null;
  foco?: string | null;
}

export interface Categoria {
  id: string;
  titulo: string;
  descripcion?: string;
}

export interface Gramatica {
  categorias: Categoria[];
  temas: Tema[];
}
