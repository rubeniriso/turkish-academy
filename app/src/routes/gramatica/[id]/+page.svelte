<script lang="ts">
  import { page } from "$app/state";
  import { api } from "#lib/api.ts";
  import Markdown from "#lib/components/Markdown.svelte";
  import type { Gramatica, Tema } from "#lib/types.ts";

  let t = $state<{ tema: Tema; cuerpo: string } | null>(null);
  let g = $state<Gramatica | null>(null);
  let error = $state("");

  $effect(() => {
    const id = page.params.id!;
    t = null;
    error = "";
    api.tema(id).then((r) => (t = r)).catch((e) => (error = String(e)));
    if (!g) api.gramatica().then((r) => (g = r));
  });

  const cat = $derived(g?.categorias.find((c) => c.id === t?.tema.categoria));
  const hermanos = $derived(g && t ? g.temas.filter((x) => x.categoria === t!.tema.categoria) : []);
</script>

{#if error}
  <p class="error">{error}</p>
{:else if t}
  <p class="sub" style="margin:0"><a href="/gramatica">Gramática</a> · {cat?.titulo ?? t.tema.categoria}{t.tema.nivel ? ` · ${t.tema.nivel}` : ""}</p>
  <h1 class="titulo">{t.tema.titulo}</h1>
  {#if t.tema.estado === "resumen"}
    <p class="note" style="max-width:74ch">Resumen. Se amplía cuando este tema sea el foco de un día.</p>
  {/if}
  <div class="layout">
    <div data-zona={t.tema.titulo}><Markdown md={t.cuerpo} /></div>
    {#if hermanos.length > 1}
      <nav class="card hermanos" data-zona={cat?.titulo ?? "Temas"} aria-label="Temas de la categoría">
        <h3>{cat?.titulo}</h3>
        {#each hermanos as h}
          <a href="/gramatica/{h.id}" class:on={h.id === t.tema.id}>{h.titulo}</a>
        {/each}
      </nav>
    {/if}
  </div>
{/if}

<style>
  .titulo { font-family: var(--read); font-size: 32px; margin-bottom: 16px; }
  .sub a { color: var(--accent); text-decoration: none; }
  .layout { display: grid; grid-template-columns: minmax(0, 1fr) 240px; gap: 32px; align-items: start; }
  .hermanos { position: sticky; top: 20px; display: flex; flex-direction: column; gap: 2px; padding: 14px; }
  .hermanos a { text-decoration: none; color: var(--ink-2); padding: 5px 8px; border-radius: 6px; font-size: 14px; }
  .hermanos a:hover { background: var(--surface-2); }
  .hermanos a.on { background: var(--accent-soft); color: var(--ink); font-weight: 600; }
</style>
