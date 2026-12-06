<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "#lib/api.ts";
  import { temasVivos, type TemaVivo } from "#lib/dialogo.ts";
  import type { Progreso } from "#lib/types.ts";

  let error = $state("");
  let cefr = $state("B1");
  let prog = $state<Progreso | null>(null);
  let temas = $state<TemaVivo[]>([]);
  let modo = $state<"alcance" | "foco">("alcance");

  const escala = $derived(prog?.progreso?.escala ?? ["desconocido", "difícil", "medio", "fácil", "dominado"]);
  const foco = $derived(prog?.estado?.foco_drill);
  const armonia = $derived(prog?.progreso?.puntos?.["armonía vocálica"]);
  const visibles = $derived(modo === "foco" ? temas.filter((t) => t.foco) : temas);

  onMount(async () => {
    try {
      const [d, p] = await Promise.all([api.dialogo(), api.progreso()]);
      prog = p;
      cefr = d.nivel_cefr;
      temas = temasVivos(d.temas, p.progreso?.puntos, p.progreso?.escala ?? escala, p.estado?.foco_drill);
    } catch (e) {
      error = String(e);
    }
  });
</script>

<h1>Diálogo</h1>
<p class="sub">
  Temas para hablar con una persona nativa. Repaso {cefr} · armonía en {armonia ?? "…"} · foco <b>{foco ?? "…"}</b>.
</p>

{#if error}<p class="error">{error}</p>{/if}

<div class="filters">
  <button class="chip" class:on={modo === "alcance"} type="button" onclick={() => (modo = "alcance")}>Al alcance</button>
  <button class="chip" class:on={modo === "foco"} type="button" onclick={() => (modo = "foco")}>Foco actual</button>
  <a class="chip" href="/dialogo/niveles">Ver niveles</a>
</div>

<div class="days">
  {#each visibles as t (t.id)}
    {#if t.abierto}
      <a class="card day" href="/dialogo/{t.id}">
        <div class="top">
          <span>{t.ambito}</span>
          {#if t.foco}<span class="chip todo">Foco actual</span>{/if}
        </div>
        <h4>{t.titulo}</h4>
        <p class="meta">{t.resumen}</p>
        <div class="chips"><span class="chip">{t.punto}</span><span class="chip ok">{t.nivel}</span></div>
      </a>
    {:else}
      <article class="card day locked">
        <div class="top"><span>{t.ambito}</span><span class="chip bad">Aún no</span></div>
        <h4>{t.titulo}</h4>
        <p class="meta">{t.resumen}</p>
        <div class="chips"><span class="chip">{t.punto}</span><span class="chip">{t.nivel ?? "—"}</span></div>
      </article>
    {/if}
  {/each}
</div>

<style>
  .days { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 16px; }
  .day { display: flex; flex-direction: column; gap: 8px; text-decoration: none; color: inherit; transition: transform .12s, border-color .12s; }
  a.day:hover { transform: translateY(-2px); border-color: var(--accent); }
  .top { display: flex; justify-content: space-between; align-items: center; gap: 8px; color: var(--muted); font-size: 12px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; }
  h4 { margin: 0; font-family: var(--read); font-size: 22px; font-weight: 600; }
  .meta { color: var(--ink-2); font-size: 13px; margin: 0; }
  .chips { display: flex; gap: 6px; flex-wrap: wrap; }
  .locked { opacity: .72; }
  .chip.bad { background: var(--bad-soft); color: var(--bad); }
</style>
