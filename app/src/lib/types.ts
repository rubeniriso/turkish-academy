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
  /** Solo en transformación: frase con las palabras que cambian entre corchetes, «Çantam [kapıda] duruyor.». */
  frase?: string;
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
  extra?: number | null;
  titulo: string;
  fecha?: string | null;
  foco?: string | null;
  tipo?: string | null;
  tematica?: string | null;
  frases?: number | null;
  portada?: string | null;
  nota?: number | null;
}

/** correccion-dia-NN.json (docs/formato-json.md §3). */
export interface ItemCorregido {
  ok: boolean;
  dada?: string | null;
  correcta?: string | null;
  tipo_error?: string | null;
  comentario?: string | null;
}

export interface Correccion {
  formato: string;
  dia: number;
  corregido_por?: string;
  nota: number;
  aciertos?: number;
  total?: number;
  items: Record<string, ItemCorregido>;
  error_mas_frecuente?: string | null;
  progreso?: Record<string, { antes: string; despues: string }>;
  siguiente_foco?: string | null;
  comentario_general?: string | null;
}

export interface DiaCorregido {
  correccion: Correccion;
  soluciones: Record<string, { respuesta: unknown; explicacion?: string | null }>;
  origen: "importada" | "repositorio";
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

export interface PromptDialogo {
  tr: string;
  es: string;
  ejemplo?: string;
  nota?: string;
}

export interface TurnoDialogo {
  quien: "nativa" | "yo";
  tr: string;
  /** Traducción, oculta hasta que se pide. */
  es?: string;
}

export interface TemaDialogo {
  id: string;
  titulo: string;
  ambito: string;
  resumen: string;
  punto: string;
  nota?: string;
  prompts?: PromptDialogo[];
  turno?: TurnoDialogo[];
}

export interface Dialogo {
  formato: string;
  nivel_cefr: string;
  temas: TemaDialogo[];
}

export interface Gramatica {
  categorias: Categoria[];
  temas: Tema[];
}

/** curso.json (docs/curso.schema.json). */
export interface Curso {
  formato: string;
  id: string;
  nombre: string;
  siglas?: string;
  descripcion?: string;
  objetivo: {
    codigo: string;
    nombre: string;
    endonimo?: string;
    escritura?: string;
    direccion?: "ltr" | "rtl";
    alfabeto?: string;
    minusculas?: Record<string, string>;
    equivalentes?: Record<string, string>;
  };
  origen: { codigo: string; nombre: string };
  nivel: { inicio: string; meta: string };
  app?: { identificador: string; binario: string };
}
