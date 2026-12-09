import { api } from "./api";
import { OPCIONES_ANKI, reloj, type NuevaTarjeta, type Opciones } from "./srs";
import type { Dia, Token } from "./types";

/** Mazo de repaso compartido por todas las vistas: qué lemas están y cuántas tarjetas tocan hoy. */
class Repaso {
  lemas = $state<Set<string>>(new Set());
  pendientes = $state(0);
  opciones = $state<Opciones>({ ...OPCIONES_ANKI });
  cargado = false;

  async cargar() {
    if (this.cargado) return;
    this.cargado = true;
    [this.opciones] = await Promise.all([api.srs.opciones(), this.recargarLemas()]);
    await this.refrescar();
  }

  async recargarLemas() {
    this.lemas = new Set(await api.srs.lemas());
  }

  reloj() {
    return reloj(this.opciones.hora_corte);
  }

  tiene(lema: string) {
    return this.lemas.has(lema);
  }

  /** Mete palabras en el mazo. Devuelve cuántas eran nuevas. */
  async anadir(tarjetas: NuevaTarjeta[]): Promise<number> {
    const antes = this.lemas.size;
    this.lemas = new Set(await api.srs.anadir(tarjetas));
    const n = this.lemas.size - antes;
    await this.refrescar();
    return n;
  }

  /** Tarjetas que quedan hoy (nuevas + aprendiendo + repaso), para el contador de la navegación. */
  async refrescar() {
    const c = (await api.srs.cola(this.reloj())).cuenta;
    this.pendientes = c.nuevas + c.aprendiendo + c.repaso;
  }

  async fijarOpciones(o: Opciones) {
    await api.srs.fijarOpciones(o);
    this.opciones = o;
    await this.refrescar();
  }
}

export const repaso = new Repaso();

const FIN_FRASE = /[.!?…]/;

/** Frases de un párrafo de tokens, con su texto. */
function frases(tokens: Token[]): Token[][] {
  const out: Token[][] = [[]];
  for (const t of tokens) {
    out[out.length - 1].push(t);
    if (!t.lema && FIN_FRASE.test(t.t)) out.push([]);
  }
  return out.filter((f) => f.some((t) => t.lema));
}

const texto = (f: Token[]) => f.map((t) => t.t).join("").trim();

/**
 * Tarjeta de una palabra con la frase de la historia donde sale por primera vez.
 * La frase traducida se toma del párrafo traducido si tiene las mismas frases que el original.
 */
export function tarjetaDe(dia: Dia, lema: string, es?: string): NuevaTarjeta {
  const glosa = es ?? dia.vocabulario.find((v) => v.lema === lema)?.es;
  for (const b of dia.historia) {
    const tokens = b.tipo === "parrafo" ? b.tokens : b.pie_tokens;
    if (!tokens) continue;
    const fs = frases(tokens);
    const i = fs.findIndex((f) => f.some((t) => t.lema === lema));
    if (i < 0) continue;
    const tok = fs[i].find((t) => t.lema === lema)!;
    const trad = b.tipo === "parrafo" && b.es ? b.es.split(/(?<=[.!?…])\s+/).filter(Boolean) : [];
    return {
      lema,
      es: glosa ?? tok.es ?? "",
      forma: tok.t,
      forma_es: tok.es ?? null,
      gram: tok.gram ?? null,
      frase: texto(fs[i]),
      frase_es: trad.length === fs.length ? trad[i] : null,
      dia: dia.dia,
    };
  }
  return { lema, es: glosa ?? "", dia: dia.dia };
}
