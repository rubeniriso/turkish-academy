<script lang="ts">
  // Ctrl+F dentro de la zona del contenido principal que se clicó por última vez.
  // Una zona es el elemento más cercano con data-zona o la clase .card; si no hay, todo <main>.
  import { tick } from "svelte";
  import { afterNavigate } from "$app/navigation";
  import { trLower } from "#lib/tr.ts";

  let { raiz }: { raiz: HTMLElement | undefined } = $props();

  let abierto = $state(false);
  let q = $state("");
  let total = $state(0);
  let actual = $state(0);
  let nombreZona = $state("");
  let input: HTMLInputElement | undefined = $state();
  let barra: HTMLElement | undefined = $state();

  let zona: HTMLElement | null = null;
  let rangos: Range[] = [];
  const conHighlight = typeof CSS !== "undefined" && "highlights" in CSS;

  function zonaDe(el: Element | null): HTMLElement | null {
    if (!raiz || !el || !raiz.contains(el)) return null;
    return (el.closest("[data-zona], .card") as HTMLElement | null) ?? raiz;
  }

  function etiqueta(z: HTMLElement): string {
    if (z === raiz) return "toda la página";
    if (z.dataset.zona) return z.dataset.zona;
    const h = z.querySelector("h1, h2, h3, .lbl, .titulo");
    return h?.textContent?.trim().slice(0, 40) || "esta tarjeta";
  }

  function zonaViva(): HTMLElement | null {
    if (zona && zona.isConnected && raiz?.contains(zona)) return zona;
    return raiz ?? null;
  }

  function visible(el: Element | null): boolean {
    if (!el) return false;
    if (el.closest("details:not([open])") && !el.closest("summary")) return false;
    return (el as HTMLElement).getClientRects().length > 0;
  }

  function limpiar() {
    if (conHighlight) {
      CSS.highlights.delete("buscar");
      CSS.highlights.delete("buscar-actual");
    }
    rangos = [];
    total = 0;
    actual = 0;
  }

  function buscar(desplazar = true) {
    limpiar();
    const z = zonaViva();
    nombreZona = z ? etiqueta(z) : "";
    const t = trLower(q);
    if (!z || !t.trim()) return;
    const w = document.createTreeWalker(z, NodeFilter.SHOW_TEXT, {
      acceptNode: (n) => {
        const p = n.parentElement;
        if (!p || p.closest("script, style, .buscador, .pop")) return NodeFilter.FILTER_REJECT;
        return visible(p) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      },
    });
    for (let n = w.nextNode(); n; n = w.nextNode()) {
      const texto = trLower(n.textContent ?? "");
      let i = texto.indexOf(t);
      while (i >= 0) {
        const r = document.createRange();
        r.setStart(n, i);
        r.setEnd(n, i + t.length);
        rangos.push(r);
        i = texto.indexOf(t, i + t.length);
      }
    }
    total = rangos.length;
    if (conHighlight && total) CSS.highlights.set("buscar", new Highlight(...rangos));
    if (total) marcar(0, desplazar);
  }

  function marcar(i: number, desplazar = true) {
    if (!total) return;
    actual = ((i % total) + total) % total;
    const r = rangos[actual];
    if (conHighlight) {
      const h = new Highlight(r);
      h.priority = 1;
      CSS.highlights.set("buscar-actual", h);
    }
    else {
      const s = getSelection();
      s?.removeAllRanges();
      s?.addRange(r);
    }
    if (desplazar) {
      const rect = r.getBoundingClientRect();
      const alto = barra?.getBoundingClientRect().bottom ?? 0;
      if (rect.top < alto + 8 || rect.bottom > innerHeight - 8) {
        scrollBy({ top: rect.top - innerHeight / 2, behavior: "smooth" });
      }
    }
  }

  async function abrir() {
    abierto = true;
    const sel = getSelection()?.toString().trim();
    if (sel && sel.length < 60 && !sel.includes("\n")) q = sel;
    await tick();
    input?.focus();
    input?.select();
    buscar();
  }

  // Al cambiar de página, la zona y las marcas anteriores ya no valen.
  afterNavigate(() => {
    zona = null;
    cerrar();
  });

  function cerrar() {
    abierto = false;
    limpiar();
  }

  function alPulsar(e: PointerEvent) {
    const el = e.target as Element;
    if (barra?.contains(el)) return;
    const z = zonaDe(el);
    if (!z) return; // clic en el navbar u otro sitio: se mantiene la zona anterior
    zona = z;
    if (abierto) buscar(false);
  }

  function alTeclear(e: KeyboardEvent) {
    const mod = e.ctrlKey || e.metaKey;
    if (mod && !e.altKey && e.key.toLowerCase() === "f") {
      e.preventDefault();
      abrir();
    } else if (abierto && e.key === "Escape") {
      e.preventDefault();
      cerrar();
    } else if (abierto && (e.key === "F3" || (mod && e.key.toLowerCase() === "g"))) {
      e.preventDefault();
      marcar(actual + (e.shiftKey ? -1 : 1));
    }
  }

  function enInput(e: KeyboardEvent) {
    if (e.key === "Enter") {
      e.preventDefault();
      marcar(actual + (e.shiftKey ? -1 : 1));
    }
  }
</script>

<svelte:window onkeydown={alTeclear} onpointerdown={alPulsar} />

{#if abierto}
  <div class="buscador card" bind:this={barra} role="search">
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7" /><path d="m20 20-3.5-3.5" /></svg>
    <input bind:this={input} bind:value={q} oninput={() => buscar()} onkeydown={enInput} placeholder="Buscar en {nombreZona}…" aria-label="Buscar en {nombreZona}" spellcheck="false" />
    <span class="cuenta">{q.trim() ? (total ? `${actual + 1} de ${total}` : "0 de 0") : ""}</span>
    <button onclick={() => marcar(actual - 1)} disabled={!total} aria-label="Anterior" title="Anterior (Mayús+Intro)">↑</button>
    <button onclick={() => marcar(actual + 1)} disabled={!total} aria-label="Siguiente" title="Siguiente (Intro)">↓</button>
    <button onclick={cerrar} aria-label="Cerrar" title="Cerrar (Esc)">✕</button>
    <div class="zona">En: <b>{nombreZona}</b></div>
  </div>
{/if}

<style>
  .buscador { position: fixed; top: 14px; right: 24px; z-index: 50; display: grid; grid-template-columns: auto 1fr auto auto auto auto; align-items: center; gap: 6px; padding: 8px 10px; width: 380px; box-shadow: 0 8px 24px rgba(0, 0, 0, .12); color: var(--ink-2); }
  input { border: 1px solid var(--line); background: var(--bg); color: var(--ink); border-radius: 6px; padding: 5px 8px; font: inherit; font-size: 14px; min-width: 0; }
  input:focus { outline: 2px solid var(--accent); outline-offset: -1px; }
  .cuenta { font-size: 12px; color: var(--muted); min-width: 48px; text-align: right; font-variant-numeric: tabular-nums; }
  button { border: 0; background: transparent; color: var(--ink-2); border-radius: 6px; width: 26px; height: 26px; cursor: pointer; }
  button:hover:not(:disabled) { background: var(--surface-2); }
  button:disabled { opacity: .4; cursor: default; }
  .zona { grid-column: 2 / -1; font-size: 12px; color: var(--muted); }
  :global(::highlight(buscar)) { background-color: color-mix(in srgb, var(--accent) 22%, transparent); }
  :global(::highlight(buscar-actual)) { background-color: #f2c94c; color: #1d2125; }
</style>
