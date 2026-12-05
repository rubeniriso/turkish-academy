import { api } from "./api";

/** Diccionario de palabras dominadas, compartido por todas las vistas. */
class Dominadas {
  lemas = $state<Set<string>>(new Set());
  /** Las que se han marcado en esta sesión, para `dominadas_nuevas` al exportar. */
  nuevas = $state<Set<string>>(new Set());
  cargado = false;

  async cargar() {
    if (this.cargado) return;
    this.lemas = new Set(await api.dominadas());
    this.cargado = true;
  }

  tiene(lema: string) {
    return this.lemas.has(lema);
  }

  async toggle(lema: string, dia: number | null = null) {
    const si = !this.lemas.has(lema);
    this.lemas = new Set(await api.setDominada(lema, si));
    const n = new Set(this.nuevas);
    si ? n.add(lema) : n.delete(lema);
    this.nuevas = n;
    api.evento("dominada_toggle", dia, { lema, estado: si });
  }
}

export const dominadas = new Dominadas();
