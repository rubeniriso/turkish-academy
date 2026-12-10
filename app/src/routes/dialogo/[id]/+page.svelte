<script lang="ts">
  import { page } from "$app/state";
  import { api } from "#lib/api.ts";
  import { temasVivos, type TemaVivo } from "#lib/dialogo.ts";
  import BarraNivel from "#lib/components/BarraNivel.svelte";
  import type { Progreso } from "#lib/types.ts";

  let error = $state("");
  let prog = $state<Progreso | null>(null);
  let tema = $state<TemaVivo | null>(null);
  let cefr = $state("B1");
  let listo = $state(false);
  let traduccion = $state(false);

  const id = $derived(page.params.id ?? "");
  const escala = $derived(prog?.progreso?.escala ?? ["desconocido", "difícil", "medio", "fácil", "dominado"]);

  $effect(() => {
    const actual = id;
    let cancel = false;
    listo = false;
    error = "";
    Promise.all([api.dialogo(), api.progreso()])
      .then(([d, p]) => {
        if (cancel) return;
        prog = p;
        cefr = d.nivel_cefr;
        const vivos = temasVivos(d.temas, p.progreso?.puntos, p.progreso?.escala ?? ["desconocido", "difícil", "medio", "fácil", "dominado"], p.estado?.foco_drill);
        tema = vivos.find((t) => t.id === actual) ?? null;
        if (!tema) error = "Ese tema no está en el diálogo.";
        listo = true;
      })
      .catch((e) => {
        if (!cancel) error = String(e);
      });
    return () => {
      cancel = true;
    };
  });
</script>

<a class="back" href="/dialogo">← Temas</a>

{#if error}<p class="error">{error}</p>{/if}
{#if !listo && !error}<p class="sub">…</p>{/if}

{#if tema}
  <h1>{tema.titulo}</h1>
  <p class="sub">{tema.ambito} · {cefr} · <b>{tema.punto}</b> en {tema.nivel ?? "—"}. Sena pregunta. Tú respondes con lo que ya usas, y lo alargas con un <a href="/gramatica/conectores">conector</a>.</p>

  {#if tema.abierto}
    <div class="reading">
      <section class="card">
        <h3>Prompts</h3>
        {#each tema.prompts ?? [] as pr, i (i)}
          <div class="prompt">
            <div class="tr">{pr.tr}</div>
            <div class="es">{pr.es}</div>
            {#if pr.ejemplo}
              <div class="pista">Puedes decir <em>{pr.ejemplo}</em>{pr.nota ? ` ${pr.nota}` : ""}</div>
            {/if}
          </div>
        {/each}
      </section>
      <div>
        <section class="card">
          <div class="cabeza">
            <h3>Un turno</h3>
            {#if (tema.turno ?? []).some((l) => l.es)}
              <button class="chip" class:on={traduccion} type="button" onclick={() => (traduccion = !traduccion)}>Traducción</button>
            {/if}
          </div>
          <div class="turno">
            {#each tema.turno ?? [] as linea, i (i)}
              <div class="burbuja" class:yo={linea.quien === "yo"} class:nativa={linea.quien === "nativa"}>
                <div class="quien">{linea.quien === "yo" ? "Rubén" : "Sena"}</div>
                <p>{linea.tr}</p>
                {#if traduccion && linea.es}<p class="es-linea">{linea.es}</p>{/if}
              </div>
            {/each}
          </div>
        </section>
        <section class="card nivel">
          <h3>Nivel de este tema</h3>
          <div class="lv">
            <span>{tema.punto}</span>
            <BarraNivel nivel={tema.nivel ?? ""} {escala} />
            <span class="lv-name">{tema.nivel ?? "—"}</span>
          </div>
          {#if tema.nota}<p class="note">{tema.nota}</p>{/if}
          <p class="ir"><a class="btn" href="/dialogo/niveles">Todos los temas</a></p>
        </section>
      </div>
    </div>
  {:else}
    <section class="card">
      <h3>Aún no</h3>
      <p class="meta">{tema.resumen}</p>
      <div class="lv">
        <span>{tema.punto}</span>
        <BarraNivel nivel={tema.nivel ?? ""} {escala} />
        <span class="lv-name">{tema.nivel ?? "—"}</span>
      </div>
      <p class="note">Este tema pide un punto en {tema.nivel ?? "desconocido"}. Se abre cuando llegue a medio.</p>
    </section>
  {/if}
{/if}

<style>
  .back { color: var(--muted); text-decoration: none; font-size: 13px; font-weight: 600; }
  .back:hover { color: var(--accent); }
  h1 { margin-top: 10px; }
  .reading { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(280px, .8fr); gap: 16px; align-items: start; }
  .prompt { display: grid; gap: 4px; padding: 14px 0; border-top: 1px solid var(--line); }
  .prompt:first-of-type { border-top: 0; padding-top: 0; }
  .tr { font-family: var(--read); font-size: 20px; line-height: 1.45; }
  .es { color: var(--ink-2); }
  .pista { color: var(--muted); font-size: 13px; }
  .pista em { font-family: var(--read); font-style: normal; color: var(--ink); }
  .turno { display: grid; gap: 8px; }
  .burbuja { border-radius: 12px; padding: 10px 12px; }
  .nativa { background: var(--surface-2); }
  .yo { background: var(--accent-soft); margin-left: 28px; }
  .quien { font-size: 11px; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; color: var(--muted); }
  .burbuja p { margin: 2px 0 0; font-family: var(--read); font-size: 17px; }
  .burbuja .es-linea { font-family: inherit; font-size: 13px; color: var(--ink-2); }
  .cabeza { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 12px; }
  .cabeza h3 { margin: 0; }
  .nivel { margin-top: 16px; }
  .lv { display: grid; grid-template-columns: 120px 1fr 86px; gap: 10px; align-items: center; font-size: 13px; }
  .lv-name { color: var(--muted); text-align: right; }
  .note { margin: 12px 0 0; }
  .ir { margin: 14px 0 0; }
  .meta { margin: 0 0 12px; color: var(--ink-2); }
  @media (max-width: 900px) {
    .reading { grid-template-columns: 1fr; }
  }
</style>
