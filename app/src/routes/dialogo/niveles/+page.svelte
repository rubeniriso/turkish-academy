<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "#lib/api.ts";
  import { temasVivos, type TemaVivo } from "#lib/dialogo.ts";
  import BarraNivel from "#lib/components/BarraNivel.svelte";
  import type { Progreso } from "#lib/types.ts";

  let error = $state("");
  let prog = $state<Progreso | null>(null);
  let temas = $state<TemaVivo[]>([]);

  const escala = $derived(prog?.progreso?.escala ?? ["desconocido", "difícil", "medio", "fácil", "dominado"]);
  const foco = $derived(prog?.estado?.foco_drill);

  onMount(async () => {
    try {
      const [d, p] = await Promise.all([api.dialogo(), api.progreso()]);
      prog = p;
      temas = temasVivos(d.temas, p.progreso?.puntos, p.progreso?.escala ?? escala, p.estado?.foco_drill);
    } catch (e) {
      error = String(e);
    }
  });
</script>

<a class="back" href="/dialogo">← Temas</a>
<h1>Nivel de cada tema</h1>
<p class="sub">
  Un tema se abre si su punto está en medio o por encima. Desconocido y difícil se quedan a la vista, cerrados. El foco de ahora es <b>{foco ?? "…"}</b>.
</p>

{#if error}<p class="error">{error}</p>{/if}

<section class="card">
  <h3>Repaso B1 · ahora</h3>
  <div class="levels">
    <div class="lv-row head"><span>Tema</span><span>Punto</span><span></span><span>Nivel</span><span>Se abre</span></div>
    {#each temas as t (t.id)}
      <div class="lv-row">
        {#if t.abierto}
          <a class="tema" href="/dialogo/{t.id}">{t.titulo}</a>
        {:else}
          <span class="tema">{t.titulo}</span>
        {/if}
        <span>{t.punto}</span>
        <BarraNivel nivel={t.nivel ?? ""} {escala} />
        <span class="lv-name">{t.nivel ?? "—"}</span>
        {#if t.foco && t.abierto}
          <span class="chip todo">Foco</span>
        {:else if t.abierto}
          <span class="chip ok">Sí</span>
        {:else}
          <span class="chip bad">No</span>
        {/if}
      </div>
    {/each}
  </div>
  <div class="legend">
    desconocido <i style="background:var(--l0)"></i><i style="background:var(--l1)"></i><i style="background:var(--l2)"></i><i style="background:var(--l3)"></i><i style="background:var(--l4)"></i> dominado
  </div>
</section>

<style>
  .back { color: var(--muted); text-decoration: none; font-size: 13px; font-weight: 600; }
  .back:hover { color: var(--accent); }
  h1 { margin-top: 10px; }
  .levels { display: grid; }
  .lv-row { display: grid; grid-template-columns: minmax(140px, 1.1fr) minmax(120px, .9fr) 1fr 86px 72px; gap: 10px; align-items: center; font-size: 13px; padding: 8px 0; border-top: 1px solid var(--line); }
  .head { color: var(--muted); font-size: 12px; font-weight: 600; border-top: 0; }
  .tema { font-family: var(--read); font-weight: 600; text-decoration: none; }
  a.tema:hover { color: var(--accent); }
  .lv-name { color: var(--muted); text-align: right; }
  .legend { display: flex; gap: 4px; align-items: center; color: var(--muted); font-size: 12px; margin-top: 12px; }
  .legend i { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
  .chip.bad { background: var(--bad-soft); color: var(--bad); }
  @media (max-width: 800px) {
    .lv-row { grid-template-columns: 1fr 1fr; }
    .head { display: none; }
  }
</style>
