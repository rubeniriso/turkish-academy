<script lang="ts">
  let { nivel = "", escala }: { nivel?: string; escala: string[] } = $props();
  const i = $derived(Math.max(0, escala.indexOf(nivel)));
</script>

<span class="lv-track" title={nivel || "—"}>
  {#each [1, 2, 3, 4] as n (n)}
    <i class={i >= n ? `f${Math.min(i, 4)}` : ""}></i>
  {/each}
</span>

<style>
  .lv-track { display: grid; grid-template-columns: repeat(4, 1fr); gap: 2px; }
  .lv-track i { height: 10px; border-radius: 3px; background: var(--l0); }
  .lv-track i.f1 { background: var(--l1); }
  .lv-track i.f2 { background: var(--l2); }
  .lv-track i.f3 { background: var(--l3); }
  .lv-track i.f4 { background: var(--l4); }
</style>
