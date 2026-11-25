<script lang="ts">
  /**
   * Research areas of the Zotero library on /about/ (P4.7, spec ZOTERO-SPEC.md changed by D-57): x = quarter
   * the item was added (only quarters with items, at equal spacing), y = number of items, one bubble per (area, quarter), size = count, colour = area.
   * Areas are OpenAlex topics grouped into the user's approved labels. svelteplot 0.14.2 (API read from the
   * installed dist/*.d.ts): Plot, Dot (x, y, r, fill, dx, dotClass, onmouseenter/leave), GridY.
   * Each bubble gets a class "zb zb-<i>" (dotClass); an observer makes it a focusable button with a label,
   * so Enter/Space/click open the pinned ZoteroPopover; hover shows a small tooltip (area, quarter, count).
   * Drawn only in the browser (svelteplot cannot lay out on the server); without JS the table carries the data.
   */
  import { Plot, Dot, GridY } from 'svelteplot';
  import ZoteroPopover from './ZoteroPopover.svelte';
  import ZoteroTableDialog from './ZoteroTableDialog.svelte';
  import type { ZoteroSnapshot } from '../../lib/zotero';
  import { quarterLabel } from '../../lib/zotero';

  interface Props {
    snapshot: ZoteroSnapshot;
    /** areas in legend order, with their colour tokens */
    areas: { name: string; token: string }[];
  }
  let { snapshot, areas }: Props = $props();

  const areaIndex = $derived(new Map(areas.map((a, i) => [a.name, i])));
  type Bubble = { i: number; area: string; quarter: string; n: number };
  const bubbles: Bubble[] = $derived(snapshot.counts.map((c, i) => ({ i, area: c.area, quarter: c.quarter, n: c.n })));
  const quarters = $derived([...new Set(snapshot.counts.map((c) => c.quarter))].sort());
  const maxN = $derived(Math.max(...bubbles.map((b) => b.n)));
  const label = (b: Bubble) => `${b.area}, ${quarterLabel(b.quarter)}: ${b.n} item${b.n === 1 ? '' : 's'}`;

  let mounted = $state(false);
  $effect(() => {
    mounted = true;
  });

  let canvas: HTMLDivElement | undefined = $state();
  let table: ZoteroTableDialog | undefined = $state();
  let tableButton: HTMLButtonElement | undefined = $state();
  function openTable(filter: { area?: string; quarter?: string } = {}) {
    const from = open?.el ?? tableButton ?? null;
    open = null;
    table?.open(filter, from);
  }
  let cw = $state(560);
  /** each area gets its own lane inside a quarter: lane width from the space per quarter (quarters at equal spacing) */
  const lane = $derived(Math.max(5, Math.min(16, (cw - 68) / quarters.length / (areas.length + 1))));
  let hover: { b: Bubble; x: number; y: number } | null = $state(null);
  let open: { b: Bubble; x: number; y: number; el: HTMLElement } | null = $state(null);

  const pos = (el: Element) => {
    const c = canvas!.getBoundingClientRect();
    const r = el.getBoundingClientRect();
    return { x: r.left + r.width / 2 - c.left, top: r.top - c.top, bottom: r.bottom - c.top };
  };
  const bubbleOf = (el: Element | null) => {
    const m = el?.closest?.('.zb')?.getAttribute('class')?.match(/\bzb-(\d+)\b/);
    return m ? bubbles[Number(m[1])] : undefined;
  };
  function openAt(el: HTMLElement, b: Bubble) {
    const p = pos(el);
    hover = null;
    open = { b, x: p.x, y: p.bottom + 6, el };
  }
  function close() {
    const el = open?.el;
    open = null;
    el?.focus();
  }

  // make every bubble a labelled, focusable button (svelteplot renders plain paths)
  $effect(() => {
    if (!canvas || !mounted) return;
    const apply = () => {
      for (const el of canvas!.querySelectorAll<SVGElement>('.zb')) {
        const b = bubbleOf(el);
        if (!b || el.getAttribute('data-zb') === String(b.i)) continue;
        el.setAttribute('data-zb', String(b.i));
        el.setAttribute('tabindex', '0');
        el.setAttribute('role', 'button');
        el.setAttribute('aria-label', label(b));
        el.setAttribute('aria-haspopup', 'dialog');
      }
    };
    apply();
    const mo = new MutationObserver(apply);
    mo.observe(canvas, { childList: true, subtree: true });
    return () => mo.disconnect();
  });

  function onclick(e: MouseEvent) {
    const el = (e.target as Element)?.closest?.('.zb') as HTMLElement | null;
    const b = bubbleOf(el);
    if (el && b) openAt(el, b);
  }
  function onkeydown(e: KeyboardEvent) {
    const el = (e.target as Element)?.closest?.('.zb') as HTMLElement | null;
    const b = bubbleOf(el);
    if (el && b && (e.key === 'Enter' || e.key === ' ')) {
      e.preventDefault();
      openAt(el, b);
    }
  }
  function enter(event: Event & { currentTarget: SVGPathElement }, d: Bubble) {
    if (open) return;
    const p = pos(event.currentTarget);
    hover = { b: d, x: p.x, y: p.top - 6 };
  }
  const leave = () => (hover = null);

  // close the popover on a click/tap outside it (and outside the bubbles)
  $effect(() => {
    if (!open) return;
    const outside = (e: PointerEvent) => {
      const t = e.target as Element;
      if (!t.closest?.('.zp') && !t.closest?.('.zb')) close();
    };
    document.addEventListener('pointerdown', outside);
    return () => document.removeEventListener('pointerdown', outside);
  });
</script>

{#if mounted}
  <ZoteroTableDialog bind:this={table} items={snapshot.items} areas={areas.map((a) => a.name)} />
{/if}
<!-- svelte-ignore a11y_no_static_element_interactions -->
<div class="ra-frame" role="figure" aria-label="Research areas of my Zotero library, per quarter" aria-describedby="research-areas-desc">
  <p id="research-areas-desc" class="visually-hidden">
    Bubbles are buttons: press Enter to list a bubble's items. All items are in the table view (button below the chart).
  </p>
  <div class="ra-canvas" bind:this={canvas} bind:clientWidth={cw} {onclick} {onkeydown}>
    {#if mounted}
      <Plot
        height={380}
        marginLeft={44}
        marginRight={24}
        marginTop={16}
        marginBottom={36}
        x={{ type: 'point', domain: quarters, padding: 0.6, tickFormat: (d) => quarterLabel(String(d)), label: false }}
        y={{ domain: [0, maxN * 1.12], grid: true, label: 'Items', tickSpacing: 50 }}
        r={{ type: 'sqrt', domain: [0, maxN], range: [5, 24] }}
        color={{ domain: areas.map((a) => a.name), scheme: areas.map((a) => `var(${a.token})`), legend: true }}>
        <GridY strokeOpacity={0.15} />
        <Dot
          data={bubbles}
          x="quarter"
          y="n"
          r="n"
          fill="area"
          fillOpacity={0.8}
          stroke={{ value: () => 'var(--color-surface)', scale: null }}
          strokeWidth={1.5}
          dx={(d: Bubble) => ((areaIndex.get(d.area) ?? 0) - (areas.length - 1) / 2) * lane}
          dotClass={(d: Bubble) => `zb zb-${d.i}`}
          onmouseenter={enter}
          onmouseleave={leave} />
      </Plot>
    {/if}
    {#if hover && !open}
      <div class="ra-tip" style={`left: ${hover.x}px; top: ${hover.y}px`} aria-hidden="true">
        <strong>{hover.b.area}</strong>
        <span>{quarterLabel(hover.b.quarter)} · {hover.b.n} item{hover.b.n === 1 ? '' : 's'}</span>
      </div>
    {/if}
    {#if open}
      <ZoteroPopover
        area={open.b.area}
        quarter={open.b.quarter}
        items={snapshot.items.filter((it) => it.area === open!.b.area && it.quarter === open!.b.quarter)}
        x={open.x}
        y={open.y}
        maxWidth={canvas?.clientWidth ?? 360}
        maxHeight={canvas?.clientHeight ?? 430}
        onclose={close}
        onmore={() => openTable({ area: open!.b.area, quarter: open!.b.quarter })} />
    {/if}
  </div>
</div>
{#if mounted}
  <!-- below the plot, on the left, just before the caption (user, 2026-11-26) -->
  <div class="ra-toolbar">
    <button type="button" class="ra-tablebtn" aria-haspopup="dialog" bind:this={tableButton} onclick={() => openTable()}>
      <svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M1.5 2.5h13v11h-13zM1.5 6h13M1.5 9.5h13M6 6v7.5" fill="none" stroke="currentColor" stroke-width="1.3" /></svg>
      Table view
    </button>
  </div>
{/if}

<style>
  .ra-toolbar {
    display: flex;
    justify-content: flex-start;
    margin-block-start: var(--space-3);
  }
  .ra-tablebtn {
    display: inline-flex;
    align-items: center;
    gap: var(--space-2);
    min-height: 2.5rem;
    padding: 0 var(--space-4);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-pill);
    background: var(--color-surface);
    color: var(--color-text);
    font-family: var(--font-mono);
    font-size: var(--step--1);
    cursor: pointer;
  }
  .ra-tablebtn:hover {
    border-color: var(--color-accent);
  }
  .ra-tablebtn svg {
    width: 1rem;
    height: 1rem;
  }
  .ra-frame {
    overflow-x: auto;
    overscroll-behavior-x: contain;
  }
  .ra-canvas {
    position: relative;
    min-width: 560px;
    min-height: 430px;
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--color-text);
  }
  :global(html:not(.js)) .ra-canvas {
    min-height: 0;
  }
  .ra-canvas :global(svg) {
    overflow: visible;
  }
  .ra-canvas :global(.zb) {
    cursor: pointer;
  }
  .ra-canvas :global(.zb:focus-visible) {
    outline: 3px solid var(--color-focus);
    outline-offset: 2px;
  }
  .ra-tip {
    position: absolute;
    z-index: 5;
    display: grid;
    gap: 2px;
    padding: var(--space-1) var(--space-2);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-1);
    background: var(--color-surface);
    font-family: var(--font-ui);
    font-size: 0.75rem;
    white-space: nowrap;
    transform: translate(-50%, -100%);
    pointer-events: none;
  }
  .ra-tip span {
    color: var(--color-muted);
  }
</style>
