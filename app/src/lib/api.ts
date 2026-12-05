// Acceso a datos. Dentro de Tauri llama a los comandos de Rust (src-tauri/src/lib.rs).
// En `npm run dev` abierto en un navegador normal, lee el repo por /repo/ (vite.config.js)
// y guarda lo del alumno en localStorage, para poder probar la interfaz sin compilar Rust.

import type { Dia, DiaResumen, Gramatica, Progreso, Tema } from "./types";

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

function sinSoluciones(d: Dia): Dia {
  for (const b of d.ejercicios) for (const it of b.items as unknown as Record<string, unknown>[]) {
    delete it.respuesta;
    delete it.explicacion;
  }
  return d;
}

export const api = {
  enTauri,

  repo: (): Promise<string | null> => (enTauri ? invoke("get_repo") : Promise.resolve("(navegador)")),
  setRepo: (ruta: string): Promise<void> => invoke("set_repo", { ruta }),

  async dias(): Promise<DiaResumen[]> {
    if (enTauri) return invoke("list_dias");
    const nums = await getJSON<string[]>("dias/");
    const v = await Promise.all(nums.map((n) => getJSON<Dia>(`dias/${n}/dia.json`)));
    return v
      .map((d) => ({ ...d, portada: d.historia.find((b) => b.tipo === "imagen")?.src ?? null }) as DiaResumen)
      .sort((a, b) => b.dia - a.dia);
  },

  async dia(n: number): Promise<Dia> {
    if (enTauri) return invoke("get_dia", { dia: n });
    return sinSoluciones(await getJSON<Dia>(`dias/${String(n).padStart(2, "0")}/dia.json`));
  },

  imagen(dia: number, src: string): Promise<string> {
    if (enTauri) return invoke("get_imagen", { dia, src });
    return Promise.resolve(`/repo/dias/${String(dia).padStart(2, "0")}/${src}`);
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
    return JSON.stringify(
      { formato: "turkish-academy/respuestas@1", dia, exportado, tiempos_min: tiemposMin, cierre, respuestas, dominadas_nuevas: dominadasNuevas, dominadas },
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
};
