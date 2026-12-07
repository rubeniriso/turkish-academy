// Repaso espaciado: copia en TypeScript de src-tauri/src/srs.rs y de la cola de db.rs, para el modo navegador.
// Dentro de Tauri manda Rust. Si cambia algo allí, cambia aquí.

export type Estado = "nueva" | "aprendiendo" | "repaso" | "reaprendiendo";

export interface Opciones {
  pasos: number[];
  graduar: number;
  facilidad_inicial: number;
  pasos_re: number[];
  min_intervalo: number;
  nuevo_intervalo: number;
  hard: number;
  max_intervalo: number;
  sanguijuela: number;
  nuevas_dia: number;
  repasos_dia: number;
  adelanto: number;
  hora_corte: number;
}

export const OPCIONES_ANKI: Opciones = {
  pasos: [60, 600],
  graduar: 1,
  facilidad_inicial: 2500,
  pasos_re: [600],
  min_intervalo: 1,
  nuevo_intervalo: 0,
  hard: 1.2,
  max_intervalo: 36500,
  sanguijuela: 8,
  nuevas_dia: 20,
  repasos_dia: 200,
  adelanto: 1200,
  hora_corte: 4,
};

const FACILIDAD_MIN = 1300;
export const MADURA = 21;

export interface Plan {
  estado: Estado;
  paso: number;
  intervalo: number;
  facilidad: number;
  vence: number;
  vence_dia: number;
  fallos: number;
  repasos: number;
  sanguijuela: boolean;
}

export const planNuevo = (): Plan => ({ estado: "nueva", paso: 0, intervalo: 0, facilidad: 0, vence: 0, vence_dia: 0, fallos: 0, repasos: 0, sanguijuela: false });

/** Lo que se manda al mazo desde una historia o desde el vocabulario. */
export interface NuevaTarjeta {
  lema: string;
  es: string;
  forma?: string | null;
  forma_es?: string | null;
  gram?: string | null;
  frase?: string | null;
  frase_es?: string | null;
  dia?: number | null;
}

export type Tarjeta = NuevaTarjeta & Plan & { id: number };

export interface Cuenta {
  nuevas: number;
  aprendiendo: number;
  repaso: number;
}

export interface Cola {
  cuenta: Cuenta;
  tarjeta: Tarjeta | null;
  previsto: [number, number, number] | null;
  proxima: number | null;
  hay_deshacer: boolean;
}

export interface Resumen {
  total: number;
  nuevas: number;
  aprendiendo: number;
  repaso: number;
  maduras: number;
  revisiones_7d: number;
  aciertos_7d: number;
  sanguijuelas: string[];
  para_dominar: { lema: string; es: string; intervalo: number }[];
  pendientes: Cuenta;
}

/** Hora del repaso: segundos Unix, día de repaso (cambia a la hora de corte, 4:00 en Anki) y cuándo empieza mañana. */
export interface Reloj {
  ahora: number;
  hoy: number;
  fin: number;
}

export function reloj(horaCorte = 4, ms = Date.now()): Reloj {
  const local = ms - new Date(ms).getTimezoneOffset() * 60_000 - horaCorte * 3_600_000;
  const hoy = Math.floor(local / 86_400_000);
  const fin = Math.floor((ms + ((hoy + 1) * 86_400_000 - local)) / 1000);
  return { ahora: Math.floor(ms / 1000), hoy, fin };
}

/** Igual que srs::semilla: [0, 1) estable para la misma tarjeta y el mismo repaso. */
export function semilla(id: number, repasos: number): number {
  const M = (1n << 64n) - 1n;
  let x = ((BigInt(id) * 0x9e3779b97f4a7c15n) & M) ^ ((BigInt(repasos) * 0xbf58476d1ce4e5b9n) & M);
  x ^= x >> 31n;
  x = (x * 0x94d049bb133111ebn) & M;
  x ^= x >> 29n;
  return Number(x % 1_000_000n) / 1_000_000;
}

function esperaHard(pasos: number[], paso: number): number {
  const actual = pasos[Math.min(paso, pasos.length - 1)];
  if (paso === 0) return pasos.length > 1 ? Math.floor((actual + pasos[1]) / 2) : Math.min(Math.floor((actual * 3) / 2), actual + 86_400);
  return actual;
}

function deltaFuzz(ivl: number): number {
  if (ivl < 2.5) return 0;
  return [[2.5, 7, 0.15], [7, 20, 0.1], [20, Infinity, 0.05]].reduce((d, [ini, fin, f]) => d + f * Math.max(0, Math.min(ivl, fin) - ini), 1);
}

const clamp = (x: number, a: number, b: number) => Math.min(Math.max(x, a), b);
/** Redondeo como f64::round de Rust (mitades lejos del cero). */
const round = (x: number) => Math.sign(x) * Math.round(Math.abs(x));

function acotar(o: Opciones, intervalo: number, minimo: number, azar: number): number {
  const max = Math.max(o.max_intervalo, 1);
  const min = Math.min(Math.max(minimo, o.min_intervalo, 1), max);
  const ivl = clamp(intervalo, min, max);
  const d = deltaFuzz(ivl);
  let bajo = clamp(round(ivl - d), min, max);
  let alto = clamp(round(ivl + d), min, max);
  if (bajo > alto) [bajo, alto] = [alto, bajo];
  if (alto === bajo && alto > 2 && alto < max) alto = bajo + 1;
  if (d === 0) return clamp(round(ivl), min, max);
  return Math.floor(bajo + azar * (1 + alto - bajo));
}

function graduar(p: Plan, intervalo: number, hoy: number): Plan {
  return { ...p, estado: "repaso", paso: 0, intervalo, vence_dia: hoy + intervalo };
}

/** Igual que srs::responder. Botón 1 Again, 2 Hard, 3 Good. */
export function responder(p: Plan, b: 1 | 2 | 3, ahora: number, hoy: number, o: Opciones, azar: number): Plan {
  let n: Plan = { ...p, repasos: p.repasos + 1 };
  if (p.estado !== "repaso") {
    const re = p.estado === "reaprendiendo";
    const pasos = re ? o.pasos_re : o.pasos;
    if (p.estado === "nueva") n = { ...n, estado: "aprendiendo", paso: 0, facilidad: o.facilidad_inicial };
    const fin = (n: Plan) => (re ? graduar(n, n.intervalo, hoy) : graduar(n, Math.max(o.graduar, 1), hoy));
    if (!pasos.length) return fin(n);
    const paso = Math.min(n.paso, pasos.length - 1);
    if (b === 1) return { ...n, paso: 0, vence: ahora + pasos[0] };
    if (b === 2) return { ...n, paso, vence: ahora + esperaHard(pasos, paso) };
    if (paso + 1 < pasos.length) return { ...n, paso: paso + 1, vence: ahora + pasos[paso + 1] };
    return fin(n);
  }
  const actual = Math.max(p.intervalo, 1);
  const tarde = Math.max(hoy - p.vence_dia, 0);
  const f = Math.max(p.facilidad, FACILIDAD_MIN);
  if (b === 1) {
    const ivl = clamp(Math.max(round(actual * o.nuevo_intervalo), o.min_intervalo), 1, Math.max(o.max_intervalo, 1));
    const u = o.sanguijuela;
    const fallos = p.fallos + 1;
    n = { ...n, facilidad: Math.max(f - 200, FACILIDAD_MIN), fallos, intervalo: ivl };
    if (u > 0 && fallos >= u && (fallos - u) % Math.max(Math.floor(u / 2), 1) === 0) n.sanguijuela = true;
    if (!o.pasos_re.length) return graduar(n, ivl, hoy);
    return { ...n, estado: "reaprendiendo", paso: 0, vence: ahora + o.pasos_re[0] };
  }
  if (b === 2) {
    const ivl = acotar(o, actual * o.hard, o.hard <= 1 ? 0 : actual + 1, azar);
    return graduar({ ...n, facilidad: Math.max(f - 150, FACILIDAD_MIN) }, ivl, hoy);
  }
  const min = o.hard <= 1 ? actual + 1 : acotar(o, actual * o.hard, actual + 1, azar) + 1;
  return graduar(n, acotar(o, ((actual + tarde / 2) * f) / 1000, min, azar), hoy);
}

/** Segundos de espera de cada botón, como srs::previsto. */
export function previsto(p: Plan, ahora: number, hoy: number, o: Opciones, azar: number): [number, number, number] {
  return ([1, 2, 3] as const).map((b) => {
    const n = responder(p, b, ahora, hoy, o, azar);
    return n.estado === "repaso" ? (n.vence_dia - hoy) * 86_400 : n.vence - ahora;
  }) as [number, number, number];
}

/** Espera corta, como la enseña Anki encima de cada botón: «<1 min», «6 min», «3 d», «1,2 meses». */
export function formatoEspera(s: number): string {
  const n = (x: number) => x.toLocaleString("es-ES", { maximumFractionDigits: 1 });
  if (s < 60) return "<1 min";
  if (s < 3600) return `${Math.round(s / 60)} min`;
  if (s < 86_400) return `${n(s / 3600)} h`;
  const d = s / 86_400;
  if (d < 30) return `${Math.round(d)} d`;
  if (d < 365) return `${n(d / 30)} ${d / 30 < 1.05 ? "mes" : "meses"}`;
  return `${n(d / 365)} ${d / 365 < 1.05 ? "año" : "años"}`;
}

// ── Cola en el navegador (misma lógica que Db::cola en db.rs) ──

export interface Revision {
  tarjeta: number;
  ts: number;
  dia: number;
  boton: number;
  estado: Estado;
  intervalo: number;
  ms: number;
  antes: Plan;
}

export interface Mazo {
  tarjetas: Tarjeta[];
  revisiones: Revision[];
}

const aprendiendo = (t: Tarjeta) => t.estado === "aprendiendo" || t.estado === "reaprendiendo";
const mezcla = (id: number) => Number((BigInt(id) * 2654435761n) % 4294967296n);

export function cuenta(m: Mazo, r: Reloj, o: Opciones, dominadas: Set<string>): Cuenta {
  const activas = m.tarjetas.filter((t) => !dominadas.has(t.lema));
  const hechas = (e: Estado) => m.revisiones.filter((x) => x.dia === r.hoy && x.estado === e).length;
  return {
    nuevas: Math.min(activas.filter((t) => t.estado === "nueva").length, Math.max(o.nuevas_dia - hechas("nueva"), 0)),
    aprendiendo: activas.filter((t) => aprendiendo(t) && t.vence < r.fin).length,
    repaso: Math.min(activas.filter((t) => t.estado === "repaso" && t.vence_dia <= r.hoy).length, Math.max(o.repasos_dia - hechas("repaso"), 0)),
  };
}

export function cola(m: Mazo, r: Reloj, o: Opciones, dominadas: Set<string>): Cola {
  const c = cuenta(m, r, o, dominadas);
  const activas = m.tarjetas.filter((t) => !dominadas.has(t.lema));
  const learn = (hasta: number) => activas.filter((t) => aprendiendo(t) && t.vence <= hasta).sort((a, b) => a.vence - b.vence || a.id - b.id)[0];
  let t: Tarjeta | undefined = learn(r.ahora);
  if (!t && c.repaso > 0)
    t = activas.filter((x) => x.estado === "repaso" && x.vence_dia <= r.hoy).sort((a, b) => a.vence_dia - b.vence_dia || mezcla(a.id) - mezcla(b.id))[0];
  if (!t && c.nuevas > 0) t = activas.filter((x) => x.estado === "nueva").sort((a, b) => a.id - b.id)[0];
  if (!t) t = learn(r.ahora + o.adelanto);
  const luego = activas.filter((x) => aprendiendo(x) && x.vence < r.fin).map((x) => x.vence);
  return {
    cuenta: c,
    tarjeta: t ?? null,
    previsto: t ? previsto(t, r.ahora, r.hoy, o, semilla(t.id, t.repasos)) : null,
    proxima: !t && luego.length ? Math.min(...luego) : null,
    hay_deshacer: m.revisiones.some((x) => x.dia === r.hoy),
  };
}

export function resumen(m: Mazo, r: Reloj, o: Opciones, dominadas: Set<string>): Resumen {
  const activas = m.tarjetas.filter((t) => !dominadas.has(t.lema));
  const semana = m.revisiones.filter((x) => x.dia > r.hoy - 7 && x.estado === "repaso");
  const para_dominar = activas
    .filter((t) => t.estado === "repaso" && t.intervalo >= MADURA)
    .sort((a, b) => b.intervalo - a.intervalo || a.lema.localeCompare(b.lema))
    .map((t) => ({ lema: t.lema, es: t.es, intervalo: t.intervalo }));
  return {
    total: activas.length,
    nuevas: activas.filter((t) => t.estado === "nueva").length,
    aprendiendo: activas.filter(aprendiendo).length,
    repaso: activas.filter((t) => t.estado === "repaso").length,
    maduras: para_dominar.length,
    revisiones_7d: semana.length,
    aciertos_7d: semana.filter((x) => x.boton > 1).length,
    sanguijuelas: activas.filter((t) => t.sanguijuela).map((t) => t.lema).sort(),
    para_dominar,
    pendientes: cuenta(m, r, o, dominadas),
  };
}
