<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "#lib/api.ts";

  let repo = $state<string | null>(null);
  let ruta = $state("");
  let msg = $state("");

  onMount(async () => {
    repo = await api.repo();
    ruta = repo ?? "";
  });

  async function elegir() {
    const { open } = await import("@tauri-apps/plugin-dialog");
    const r = await open({ directory: true, title: "Carpeta del repositorio turkish-academy" });
    if (typeof r === "string") ruta = r;
  }

  async function guardar() {
    try {
      await api.setRepo(ruta);
      repo = ruta;
      msg = "Guardado.";
    } catch (e) {
      msg = String(e);
    }
  }
</script>

<h1>Ajustes</h1>
<p class="sub">La app lee los días de la carpeta del repositorio y guarda tu progreso en local.</p>

<div class="card" style="max-width: 720px">
  <h3>Carpeta del repositorio</h3>
  {#if api.enTauri}
    <div class="fila">
      <input bind:value={ruta} placeholder="/home/ruben/turkish-academy" />
      <button class="btn" onclick={elegir}>Elegir…</button>
      <button class="btn primary" onclick={guardar} disabled={!ruta || ruta === repo}>Guardar</button>
    </div>
    <p class="note">Debe contener <code>AGENTS.md</code> y la carpeta <code>dias/</code>. También se puede fijar con la variable <code>TURKISH_ACADEMY_REPO</code>.</p>
    {#if msg}<p class:error={msg !== "Guardado."}>{msg}</p>{/if}
  {:else}
    <p class="note">Modo navegador (desarrollo): se lee el repo desde el servidor de Vite y lo tuyo se guarda en el navegador.</p>
  {/if}
</div>

<style>
  .fila { display: flex; gap: 8px; margin-bottom: 12px; }
  input { flex: 1; border: 1px solid var(--line); background: var(--bg); color: var(--ink); border-radius: 9px; padding: 8px 12px; font: inherit; }
</style>
