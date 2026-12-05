<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "#lib/api.ts";
  import type { Gramatica, Progreso } from "#lib/types.ts";

  let g = $state<Gramatica | null>(null);
  let prog = $state<Progreso | null>(null);
  let error = $state("");

  onMount(async () => {
    try {
      [g, prog] = await Promise.all([api.gramatica(), api.progreso()]);
    } catch (e) {
      error = String(e);
    }
  });

  const nivelDe = (foco?: string | null) => (foco ? prog?.progreso?.puntos[foco] : undefined);
  const actual = $derived(prog?.estado?.foco_drill);
</script>

<h1>Gramática</h1>
<p class="sub">Todos los temas, por categorías. Al lado, tu nivel en cada uno.</p>
{#if error}<p class="error">{error}</p>{/if}

{#if g}
  {#each g.categorias as c}
    {@const temas = g.temas.filter((t) => t.categoria === c.id)}
    {#if temas.length}
      <section class="cat" data-zona={c.titulo}>
        <h2>{c.titulo}</h2>
        {#if c.descripcion}<p class="desc">{c.descripcion}</p>{/if}
        <div class="temas">
          {#each temas as t}
            <a class="card tema" class:actual={t.foco && t.foco === actual} href="/gramatica/{t.id}">
              <span class="titulo">{t.titulo}</span>
              <span class="meta">
                {#if t.nivel}<span class="chip">{t.nivel}</span>{/if}
                {#if t.foco && t.foco === actual}<span class="chip todo">Foco actual</span>{/if}
                {#if nivelDe(t.foco)}<span class="nivel">{nivelDe(t.foco)}</span>{/if}
                {#if t.estado === "resumen"}<span class="nivel">resumen</span>{/if}
              </span>
            </a>
          {/each}
        </div>
      </section>
    {/if}
  {/each}
{/if}

<style>
  .cat { margin-bottom: 28px; }
  h2 { font-size: 17px; margin: 0 0 2px; }
  .desc { color: var(--muted); font-size: 13px; margin: 0 0 12px; }
  .temas { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 10px; }
  .tema { padding: 12px 14px; text-decoration: none; display: flex; flex-direction: column; gap: 6px; transition: border-color .12s; }
  .tema:hover { border-color: var(--accent); }
  .tema.actual { border-color: var(--accent); }
  .titulo { font-family: var(--read); font-size: 16px; font-weight: 600; }
  .meta { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
  .nivel { color: var(--muted); font-size: 12px; }
</style>
