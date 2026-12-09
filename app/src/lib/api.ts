// Acceso a datos. Dentro de Tauri llama a los comandos de Rust (src-tauri/src/lib.rs).
// En `npm run dev` abierto en un navegador normal, lee el repo por /repo/ (vite.config.js)
// y guarda lo del alumno en localStorage, para poder probar la interfaz sin compilar Rust.

import type { Correccion, Curso, Dia, DiaCorregido, DiaResumen, Dialogo, Gramatica, Progreso, Tema } from "./types";
import * as srs from "./srs";
import type { Cola, Mazo, NuevaTarjeta, Opciones, Reloj, Resumen } from "./srs";

const enTauri = typeof window !== "undefined" && "__TAURI_INTERNALS__" in window;

async function invoke<T>(cmd: string, args?: Record<string, unknown>): Promise<T> {
  const { invoke } = await import("@tauri-apps/api/core");
  return invoke<T>(cmd, args);
}

const ls = {
  get<T>(k: string, d: T): T {
    try {
      return JSON.parse(localStorage.getItem(k) ?? "") as T;
    } catch {
      return d;
    }
  },
  set(k: string, v: unknown) {
    localStorage.setItem(k, JSON.stringify(v));
  },
};

async function getJSON<T>(rel: string): Promise<T> {
  const r = await fetch(`/repo/${rel}`);
  if (!r.ok) throw new Error(`${rel}: ${r.status}`);
  return r.json();
}

/** Frontmatter `clave: valor` entre `---`, como en src-tauri/src/repo.rs. */
function partirTema(id: string, md: string): { tema: Tema; cuerpo: string } {
  const m: Record<string, string> = {};
  let cuerpo = md;
  const r = md.match(/^---\n([\s\S]*?)\n---\n/);
  if (r) {
    for (const l of r[1].split("\n")) {
      const i = l.indexOf(":");
      if (i > 0) m[l.slice(0, i).trim()] = l.slice(i + 1).trim();
    }
    cuerpo = md.slice(r[0].length).trimStart();
  }
  return {
    tema: { id, titulo: m.titulo ?? id, categoria: m.categoria ?? "", orden: Number(m.orden ?? 99), nivel: m.nivel, estado: m.estado, foco: m.foco },
    cuerpo,
  };
}

async function getText(rel: string): Promise<string> {
  const r = await fetch(`/repo/${rel}`);
  if (!r.ok) throw new Error(`${rel}: ${r.status}`);
  return r.text();
}

const nn = (n: number) => String(n).padStart(2, "0");

/** Misma comprobación que repo::validar_correccion en Rust. */
export function validarCorreccion(v: unknown, dia?: number): Correccion {
  const c = v as Correccion;
  if (!c || typeof c !== "object" || !String(c.formato ?? "").startsWith("turkish-academy/correccion@"))
    throw new Error("No es una corrección: el campo formato debe ser turkish-academy/correccion@1.");
  if (typeof c.dia !== "number") throw new Error("La corrección no dice de qué día es (campo dia).");
  if (dia != null && c.dia !== dia) throw new Error(`Esta corrección es del día ${c.dia}, no del día ${dia}.`);
  if (typeof c.nota !== "number") throw new Error("Falta la nota (0–10).");
  if (c.nota < 0 || c.nota > 10) throw new Error(`La nota ${c.nota} no está entre 0 y 10.`);
  if (!c.items || typeof c.items !== "object") throw new Error("Faltan los items corregidos.");
  return c;
}

/** Navegador: importada en localStorage, si no la del repo (rutas de repo::rutas_correccion). */
async function correccionNavegador(n: number): Promise<{ c: Correccion; origen: DiaCorregido["origen"] } | null> {
  const local = ls.get<Correccion | null>(`ta-corr-${n}`, null);
  if (local) return { c: local, origen: "importada" };
  for (const rel of [`dia-${nn(n)}/correccion-dia-${nn(n)}.json`, `dias/${nn(n)}/correccion.json`, `output/dia-${nn(n)}/correccion-dia-${nn(n)}.json`]) {
    const v = await getJSON<unknown>(rel).catch(() => null);
    if (v) {
      try {
        return { c: validarCorreccion(v, n), origen: "repositorio" };
      } catch {
        /* siguiente */
      }
    }
  }
  return null;
}

function sinSoluciones(d: Dia): Dia {
  for (const b of d.ejercicios) for (const it of b.items as unknown as Record<string, unknown>[]) {
    delete it.respuesta;
    delete it.explicacion;
  }
  return d;
}

// Mazo de repaso en el navegador: mismo comportamiento que db.rs, guardado en localStorage.
const mazoLocal = {
  leer: (): Mazo => ls.get<Mazo>("ta-mazo", { tarjetas: [], revisiones: [] }),
  opciones: (): Opciones => ({ ...srs.OPCIONES_ANKI, ...ls.get<Partial<Opciones>>("ta-srs-opciones", {}) }),
  async cola(r: Reloj): Promise<Cola> {
    return srs.cola(mazoLocal.leer(), r, mazoLocal.opciones(), new Set(await api.dominadas()));
  },
};

export const api = {
  enTauri,

  repo: (): Promise<string | null> => (enTauri ? invoke("get_repo") : Promise.resolve("(navegador)")),
  setRepo: (ruta: string): Promise<void> => invoke("set_repo", { ruta }),

  /** curso.json del curso abierto. */
  curso: (): Promise<Curso> => (enTauri ? invoke("get_curso") : getJSON<Curso>("curso.json")),

  async dias(): Promise<DiaResumen[]> {
    if (enTauri) return invoke("list_dias");
    const nums = await getJSON<string[]>("dias/");
    const v = await Promise.all(nums.map((n) => getJSON<Dia>(`dias/${n}/dia.json`)));
    const notas = await Promise.all(v.map(async (d) => (await correccionNavegador(d.dia))?.c.nota ?? null));
    return v
      .map((d, i) => ({ ...d, portada: d.historia.find((b) => b.tipo === "imagen")?.src ?? null, nota: notas[i] }) as DiaResumen)
      .sort((a, b) => b.dia - a.dia);
  },

  async dia(n: number): Promise<Dia> {
    if (enTauri) return invoke("get_dia", { dia: n });
    return sinSoluciones(await getJSON<Dia>(`dias/${String(n).padStart(2, "0")}/dia.json`));
  },

  /** Corrección y soluciones del día, o null si aún no está corregido. */
  async correccion(n: number): Promise<DiaCorregido | null> {
    if (enTauri) return invoke("get_correccion", { dia: n });
    const r = await correccionNavegador(n);
    if (!r) return null;
    const d = await getJSON<Dia>(`dias/${nn(n)}/dia.json`);
    const soluciones: DiaCorregido["soluciones"] = {};
    for (const b of d.ejercicios) for (const it of b.items as unknown as { id: string; respuesta: unknown; explicacion?: string }[])
      soluciones[it.id] = { respuesta: it.respuesta, explicacion: it.explicacion };
    return { correccion: r.c, soluciones, origen: r.origen };
  },

  /** Guarda una corrección pegada o leída de un archivo. Devuelve el día. */
  async importarCorreccion(texto: string, dia?: number): Promise<number> {
    if (enTauri) return invoke("import_correccion", { dia: dia ?? null, texto });
    let v: unknown;
    try {
      v = JSON.parse(texto.trim());
    } catch (e) {
      throw new Error(`No es un JSON válido: ${(e as Error).message}`);
    }
    const c = validarCorreccion(v, dia);
    ls.set(`ta-corr-${c.dia}`, c);
    return c.dia;
  },

  async borrarCorreccion(n: number): Promise<void> {
    if (enTauri) return invoke("delete_correccion", { dia: n });
    localStorage.removeItem(`ta-corr-${n}`);
  },

  imagen(dia: number, src: string): Promise<string> {
    if (enTauri) return invoke("get_imagen", { dia, src });
    return Promise.resolve(`/repo/dias/${String(dia).padStart(2, "0")}/${src}`);
  },

  async dialogo(): Promise<Dialogo> {
    if (enTauri) return invoke("get_dialogo");
    return getJSON<Dialogo>("programa/dialogo.json");
  },

  async progreso(): Promise<Progreso> {
    if (enTauri) return invoke("get_progreso");
    const [progreso, fallos, estado] = await Promise.all([
      getJSON("analitica/progreso.json"),
      getJSON("analitica/fallos.json"),
      getJSON("programa/estado.json"),
    ]);
    return { progreso, fallos, estado } as Progreso;
  },

  async gramatica(): Promise<Gramatica> {
    if (enTauri) return invoke("list_gramatica");
    const [categorias, ids] = await Promise.all([getJSON<Gramatica["categorias"]>("gramatica/categorias.json"), getJSON<string[]>("gramatica/")]);
    const temas = (await Promise.all(ids.map(async (id) => partirTema(id, await getText(`gramatica/${id}.md`)).tema)))
      .sort((a, b) => a.categoria.localeCompare(b.categoria) || a.orden - b.orden || a.id.localeCompare(b.id));
    return { categorias, temas };
  },

  async tema(id: string): Promise<{ tema: Tema; cuerpo: string }> {
    if (enTauri) return invoke("get_gramatica", { id });
    return partirTema(id, await getText(`gramatica/${id}.md`));
  },

  async dominadas(): Promise<string[]> {
    if (enTauri) return invoke("get_dominadas");
    const local = ls.get<string[] | null>("ta-dominadas", null);
    return local ?? (await getJSON<string[]>("analitica/dominadas.json").catch(() => []));
  },

  async setDominada(lema: string, dominada: boolean): Promise<string[]> {
    if (enTauri) return invoke("set_dominada", { lema, dominada });
    const s = new Set(await api.dominadas());
    dominada ? s.add(lema) : s.delete(lema);
    ls.set("ta-dominadas", [...s]);
    return [...s];
  },

  respuestas(dia: number): Promise<Record<string, string>> {
    if (enTauri) return invoke("get_respuestas", { dia });
    return Promise.resolve(ls.get(`ta-resp-${dia}`, {}));
  },

  async guardarRespuesta(dia: number, item: string, valor: string): Promise<void> {
    if (enTauri) return invoke("save_respuesta", { dia, item, valor });
    const r = ls.get<Record<string, string>>(`ta-resp-${dia}`, {});
    r[item] = valor;
    ls.set(`ta-resp-${dia}`, r);
  },

  evento(tipo: string, dia: number | null, datos: Record<string, unknown> = {}): void {
    if (enTauri) invoke("log_evento", { tipo, dia, datos }).catch(() => {});
  },

  /** Devuelve el JSON de respuestas. Si hay `ruta`, Rust lo escribe en disco. */
  async exportar(dia: number, tiemposMin: Record<string, number>, dominadasNuevas: string[], ruta?: string): Promise<string> {
    const exportado = new Date().toISOString();
    if (enTauri)
      return invoke("export_respuestas", { dia, exportado, tiemposMin, dominadasNuevas, ruta: ruta ?? null });
    const { cierre = null, ...respuestas } = await api.respuestas(dia);
    const dominadas = (await api.dominadas()).sort();
    const sanguijuelas = (await api.srs.resumen(srs.reloj())).sanguijuelas;
    return JSON.stringify(
      { formato: "turkish-academy/respuestas@1", dia, exportado, tiempos_min: tiemposMin, cierre, respuestas, dominadas_nuevas: dominadasNuevas, dominadas, sanguijuelas },
      null,
      2,
    ) + "\n";
  },

  /** Diálogo nativo de guardado. Fuera de Tauri, descarga el archivo. */
  async guardarComo(nombre: string, contenido: () => Promise<string>, conRuta: (ruta: string) => Promise<string>): Promise<string | null> {
    if (enTauri) {
      const { save } = await import("@tauri-apps/plugin-dialog");
      const ruta = await save({ defaultPath: nombre, filters: [{ name: "JSON", extensions: ["json"] }] });
      if (!ruta) return null;
      await conRuta(ruta);
      return ruta;
    }
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([await contenido()], { type: "application/json" }));
    a.download = nombre;
    a.click();
    return nombre;
  },

  /** Repaso espaciado tipo Anki. En Tauri, comandos srs_* de lib.rs. */
  srs: {
    async opciones(): Promise<Opciones> {
      if (enTauri) return invoke("srs_opciones");
      return mazoLocal.opciones();
    },

    async fijarOpciones(opciones: Opciones): Promise<void> {
      if (enTauri) return invoke("srs_fijar_opciones", { opciones });
      ls.set("ta-srs-opciones", opciones);
    },

    cola(reloj: Reloj): Promise<Cola> {
      if (enTauri) return invoke("srs_cola", { reloj });
      return mazoLocal.cola(reloj);
    },

    /** Botón 1 (Again), 2 (Hard) o 3 (Good). Devuelve la cola siguiente. */
    async responder(id: number, boton: 1 | 2 | 3, reloj: Reloj, ms: number): Promise<Cola> {
      if (enTauri) return invoke("srs_responder", { id, boton, reloj, ms });
      const m = mazoLocal.leer();
      const t = m.tarjetas.find((x) => x.id === id);
      if (!t) throw new Error("Esa tarjeta ya no está en el mazo.");
      const { id: _, lema, es, forma, forma_es, gram, frase, frase_es, dia, ...antes } = t;
      const n = srs.responder(antes, boton, reloj.ahora, reloj.hoy, mazoLocal.opciones(), srs.semilla(id, t.repasos));
      m.revisiones.push({ tarjeta: id, ts: reloj.ahora, dia: reloj.hoy, boton, estado: t.estado, intervalo: n.intervalo, ms: Math.min(Math.max(ms, 0), 60_000), antes });
      Object.assign(t, n);
      ls.set("ta-mazo", m);
      return mazoLocal.cola(reloj);
    },

    async deshacer(reloj: Reloj): Promise<Cola> {
      if (enTauri) return invoke("srs_deshacer", { reloj });
      const m = mazoLocal.leer();
      const r = m.revisiones.pop();
      const t = r && m.tarjetas.find((x) => x.id === r.tarjeta);
      if (t && r) Object.assign(t, r.antes);
      ls.set("ta-mazo", m);
      const c = await mazoLocal.cola(reloj);
      // Como Anki: tras deshacer vuelve a salir esa misma tarjeta.
      if (t && !(await api.dominadas()).includes(t.lema)) {
        const o = mazoLocal.opciones();
        return { ...c, tarjeta: t, previsto: srs.previsto(t, reloj.ahora, reloj.hoy, o, srs.semilla(t.id, t.repasos)), proxima: null };
      }
      return c;
    },

    /** Mete palabras en el mazo (sin duplicar) y devuelve todos los lemas que hay en él. */
    async anadir(tarjetas: NuevaTarjeta[]): Promise<string[]> {
      if (enTauri) return invoke("srs_anadir", { tarjetas });
      const m = mazoLocal.leer();
      let id = Math.max(0, ...m.tarjetas.map((t) => t.id));
      for (const t of tarjetas) {
        const lema = t.lema.trim();
        if (lema && !m.tarjetas.some((x) => x.lema === lema)) m.tarjetas.push({ ...t, lema, id: ++id, ...srs.planNuevo() });
      }
      ls.set("ta-mazo", m);
      return m.tarjetas.map((t) => t.lema);
    },

    lemas(): Promise<string[]> {
      if (enTauri) return invoke("srs_lemas");
      return Promise.resolve(mazoLocal.leer().tarjetas.map((t) => t.lema));
    },

    async resumen(reloj: Reloj): Promise<Resumen> {
      if (enTauri) return invoke("srs_resumen", { reloj });
      return srs.resumen(mazoLocal.leer(), reloj, mazoLocal.opciones(), new Set(await api.dominadas()));
    },
  },
};
