<script lang="ts">
  /**
   * Pinned popover for one bubble of the research-areas chart (P4.7). role="dialog" with a label; receives
   * focus when opened; closes on Esc, on a click/tap outside, or when another bubble opens; the parent
   * returns focus to the bubble. Lists the bubble's items sorted by author, at most 8, then "+N more"
   * opening the table view filtered to that area and quarter.
   */
  import type { ZoteroItem } from '../../lib/zotero';
  import { quarterLabel } from '../../lib/zotero';

  interface Props {
    area: string;
    quarter: string;
    items: ZoteroItem[];
    x: number;
    y: number;
    maxWidth: number;
    /** height of the chart area: the popover stays inside it (moves up, or scrolls inside itself) */
    maxHeight: number;
    onclose: () => void;
    /** open the table view filtered to this area and quarter */
    onmore: () => void;
  }
  let { area, quarter, items, x, y, maxWidth, maxHeight, onclose, onmore }: Props = $props();

  const MAX = 8;
  const sorted = $derived([...items].sort((a, b) => (a.author ?? '').localeCompare(b.author ?? '') || (a.doi ?? '').localeCompare(b.doi ?? '')));
  const shown = $derived(sorted.slice(0, MAX));
  const more = $derived(sorted.length - shown.length);
  const label = $derived(`${area}, ${quarterLabel(quarter)}: ${items.length} item${items.length === 1 ? '' : 's'}`);

  let box: HTMLDivElement | undefined = $state();
  const width = $derived(Math.min(340, maxWidth - 16));
  const left = $derived(Math.max(8, Math.min(x - width / 2, maxWidth - width - 8)));
  let height = $state(0);
  const top = $derived(Math.max(8, Math.min(y, maxHeight - height - 8)));

  $effect(() => {
    box?.focus();
  });

  function keydown(e: KeyboardEvent) {
    if (e.key === 'Escape') {
      e.preventDefault();
      onclose();
    }
  }
</script>

<div
  class="zp"
  role="dialog"
  aria-label={label}
  tabindex="-1"
  bind:this={box}
  bind:offsetHeight={height}
  onkeydown={keydown}
  style={`left: ${left}px; top: ${top}px; width: ${width}px; max-height: ${Math.max(160, maxHeight - 16)}px`}>
  <div class="zp__head">
    <strong>{area}</strong>
    <span>{quarterLabel(quarter)} · {items.length} item{items.length === 1 ? '' : 's'}</span>
    <button type="button" class="zp__close" aria-label="Close" onclick={onclose}>×</button>
  </div>
  <ul class="zp__list">
    {#each shown as it (it.doi ?? it.author)}
      <li>
        <span class="zp__text">
          {[it.author ?? 'Unknown author', quarterLabel(it.quarter), it.institution].filter(Boolean).join(' · ')}
        </span>
        {#if it.doi}
          <a class="zp__doi" href={`https://doi.org/${it.doi}`} target="_blank" rel="noopener noreferrer" aria-label={`DOI ${it.doi}, opens doi.org`}>
            <svg viewBox="0 0 16 16" aria-hidden="true" focusable="false">
              <circle cx="8" cy="8" r="7" fill="none" stroke="currentColor" stroke-width="1.5" />
              <text x="8" y="10.6" text-anchor="middle" font-size="6.4" font-weight="700" fill="currentColor" font-family="system-ui, sans-serif">DOI</text>
            </svg>
          </a>
        {/if}
      </li>
    {/each}
  </ul>
  {#if more > 0}
    <button type="button" class="zp__more" onclick={onmore}>+{more} more in the table view</button>
  {/if}
</div>

<style>
  .zp {
    position: absolute;
    overflow-y: auto;
    z-index: 10;
    padding: var(--space-3);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-2);
    background: var(--color-surface);
    color: var(--color-text);
    font-family: var(--font-ui);
    font-size: 0.8125rem;
    box-shadow: 0 6px 20px color-mix(in srgb, var(--color-text) 18%, transparent);
  }
  .zp:focus-visible {
    outline: 3px solid var(--color-focus);
  }
  .zp__head {
    display: grid;
    grid-template-columns: 1fr auto;
    column-gap: var(--space-2);
    margin-block-end: var(--space-2);
  }
  .zp__head span {
    grid-column: 1;
    color: var(--color-muted);
    font-family: var(--font-mono);
    font-size: 0.75rem;
  }
  .zp__close {
    grid-column: 2;
    grid-row: 1 / span 2;
    align-self: start;
    min-width: 2.75rem;
    min-height: 2.75rem;
    margin: calc(-1 * var(--space-2));
    border: 0;
    background: transparent;
    color: var(--color-muted);
    font-size: 1.25rem;
    cursor: pointer;
  }
  .zp__list {
    display: grid;
    gap: var(--space-1);
    margin: 0;
    padding: 0;
    list-style: none;
  }
  .zp__list li {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: var(--space-2);
  }
  .zp__doi {
    display: inline-flex;
    flex: none;
    align-items: center;
    justify-content: center;
    min-width: 2.75rem;
    min-height: 2.75rem;
    margin: -0.75rem -0.5rem;
    color: var(--color-accent);
  }
  .zp__doi svg {
    width: 1.1rem;
    height: 1.1rem;
  }
  .zp__more {
    display: inline-flex;
    align-items: center;
    min-height: 2.75rem;
    padding: 0;
    border: 0;
    background: transparent;
    color: var(--color-accent);
    font: inherit;
    font-size: 0.8125rem;
    text-decoration: underline;
    cursor: pointer;
  }
</style>
