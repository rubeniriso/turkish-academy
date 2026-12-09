<script lang="ts">
  import { curso } from "#lib/curso.svelte.ts";
  import { onMount } from "svelte";
  import { api } from "#lib/api.ts";
  import { repaso } from "#lib/repaso.svelte.ts";
  import { OPCIONES_ANKI } from "#lib/srs.ts";

  let repo = $state<string | null>(null);
  let ruta = $state("");
  let msg = $state("");

  let nuevas = $state(OPCIONES_ANKI.nuevas_dia);
  let repasos = $state(OPCIONES_ANKI.repasos_dia);
  let msgRepaso = $state("");

  onMount(async () => {
    repo = await api.repo();
    ruta = repo ?? "";
    await repaso.cargar();
    nuevas = repaso.opciones.nuevas_dia;
    repasos = repaso.opciones.repasos_dia;
  });

  async function guardarRepaso(n = nuevas, r = repasos) {
    const ok = (x: number) => Number.isInteger(x) && x >= 0 && x <= 9999;
    if (!ok(n) || !ok(r)) return (msgRepaso = "Pon números enteros entre 0 y 9999.");
    await repaso.fijarOpciones({ ...repaso.opciones, nuevas_dia: n, repasos_dia: r });
    [nuevas, repasos] = [n, r];
    msgRepaso = "Guardado.";
  }

  async function elegir() {
    const { open } = await import("@tauri-apps/plugin-dialog");
    const r = await open({ directory: true, title: `Carpeta del curso ${curso.datos.nombre}` });
    if (typeof r === "string") ruta = r;
  }

  async function guardar() {
    try {
      await api.setRepo(ruta);
      repo = await api.repo();
      ruta = repo ?? ruta;
      await curso.cargar();
      msg = "Guardado.";
    } catch (e) {
      msg = String(e);
    }
  }
</script>

<h1>Ajustes</h1>
<p class="sub">La app lee los días de la carpeta del curso y guarda tu progreso en local.</p>

<div class="card" style="max-width: 720px; margin-bottom: 16px">
  <h3>Curso</h3>
  <p><b>{curso.datos.nombre}</b>: aprendes <b>{curso.objetivo}</b> desde el <b>{curso.origen}</b>, de {curso.datos.nivel.inicio} a {curso.datos.nivel.meta}.</p>
  <p class="note">Sale de <code>curso.json</code>. Para otro idioma o nivel: <code>docs/nuevo-idioma.md</code> en el repositorio.</p>
</div>

<div class="card" style="max-width: 720px">
  <h3>Carpeta del curso</h3>
  {#if api.enTauri}
    <div class="fila">
      <input bind:value={ruta} placeholder="/home/ruben/language-academy" />
      <button class="btn" onclick={elegir}>Elegir…</button>
      <button class="btn primary" onclick={guardar} disabled={!ruta || ruta === repo}>Guardar</button>
    </div>
    <p class="note">La carpeta del curso (con <code>curso.json</code> y <code>dias/</code>) o el repositorio clonado que la contiene en <code>cursos/</code>. También se puede fijar con la variable <code>LANGUAGE_ACADEMY_CURSO</code>.</p>
    {#if msg}<p class:error={msg !== "Guardado."}>{msg}</p>{/if}
  {:else}
    <p class="note">Modo navegador (desarrollo): se lee el repo desde el servidor de Vite y lo tuyo se guarda en el navegador.</p>
  {/if}
</div>

<div class="card" style="max-width: 720px; margin-top: 16px">
  <h3>Repaso</h3>
  <p class="note">Como Anki por defecto: pasos de 1 y 10 minutos, se gradúa a 1 día, facilidad inicial del 250 %, Hard × 1,2 y el día empieza a las 4:00. Aquí solo cambian los límites diarios.</p>
  <div class="limites">
    <label>Nuevas al día <input type="number" min="0" max="9999" bind:value={nuevas} /></label>
    <label>Repasos al día <input type="number" min="0" max="9999" bind:value={repasos} /></label>
    <button class="btn primary" onclick={() => guardarRepaso()}>Guardar</button>
    <button class="btn" onclick={() => guardarRepaso(OPCIONES_ANKI.nuevas_dia, OPCIONES_ANKI.repasos_dia)}>Valores de Anki (20 y 200)</button>
  </div>
  {#if msgRepaso}<p class:error={msgRepaso !== "Guardado."}>{msgRepaso}</p>{/if}
</div>

<style>
  .limites { display: flex; gap: 10px; align-items: flex-end; flex-wrap: wrap; }
  .limites label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: var(--ink-2); }
  .limites input { width: 120px; flex: none; }
  .fila { display: flex; gap: 8px; margin-bottom: 12px; }
  input { flex: 1; border: 1px solid var(--line); background: var(--bg); color: var(--ink); border-radius: 9px; padding: 8px 12px; font: inherit; }
</style>
