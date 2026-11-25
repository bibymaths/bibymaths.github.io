<script lang="ts">
  /**
   * "Table view" of the research-areas chart (P4.7, user request at "publish"): a modal <dialog> (showModal:
   * background inert and blurred, Esc or a backdrop click closes, focus returns to the opener), the same pattern
   * as the /software/ quick search. Filters: text (author, institution, DOI), area, quarter; sortable columns
   * (buttons in the headers, aria-sort). open({ area, quarter }) pre-filters, e.g. from a bubble's "+N more".
   * Without JS the server-rendered table in ResearchAreas.astro is shown instead.
   */
  import { tick } from 'svelte';
  import type { ZoteroItem } from '../../lib/zotero';
  import { quarterLabel } from '../../lib/zotero';

  interface Props {
    items: ZoteroItem[];
    areas: string[];
  }
  let { items, areas }: Props = $props();

  let dialog: HTMLDialogElement | undefined = $state();
  let search: HTMLInputElement | undefined = $state();
  let opener: HTMLElement | null = null;

  let q = $state('');
  let area = $state('');
  let quarter = $state('');
  type Key = 'author' | 'area' | 'quarter' | 'institution';
  let sortKey: Key = $state('quarter');
  let sortDir: 1 | -1 = $state(-1);

  const quarters = $derived([...new Set(items.map((i) => i.quarter))].sort().reverse());
  const rows = $derived.by(() => {
    const needle = q.trim().toLowerCase();
    const out = items.filter(
      (i) =>
        (!area || i.area === area) &&
        (!quarter || i.quarter === quarter) &&
        (!needle || [i.author, i.institution, i.doi].some((v) => (v ?? '').toLowerCase().includes(needle))),
    );
    const val = (i: ZoteroItem) => (i[sortKey] ?? '').toLowerCase();
    return out.sort((a, b) => val(a).localeCompare(val(b)) * sortDir || (a.author ?? '').localeCompare(b.author ?? ''));
  });

  export async function open(filter: { area?: string; quarter?: string } = {}, from: HTMLElement | null = null) {
    if (!dialog) return;
    opener = from ?? (document.activeElement as HTMLElement | null);
    area = filter.area ?? '';
    quarter = filter.quarter ?? '';
    q = '';
    if (!dialog.open) dialog.showModal();
    await tick();
    search?.focus();
  }
  function close() {
    dialog?.close();
  }
  function onclose() {
    const back = opener;
    opener = null;
    back?.focus();
  }
  function sortBy(k: Key) {
    if (sortKey === k) sortDir = sortDir === 1 ? -1 : 1;
    else {
      sortKey = k;
      sortDir = k === 'quarter' ? -1 : 1;
    }
  }
  const ariaSort = (k: Key) => (sortKey === k ? (sortDir === 1 ? 'ascending' : 'descending') : 'none');
  function reset() {
    q = '';
    area = '';
    quarter = '';
    search?.focus();
  }
  const COLS: { key: Key; label: string }[] = [
    { key: 'author', label: 'Author' },
    { key: 'area', label: 'Area' },
    { key: 'quarter', label: 'Added' },
    { key: 'institution', label: 'Institution (first author)' },
  ];
</script>

<dialog
  bind:this={dialog}
  class="zt-dialog"
  aria-labelledby="zt-title"
  {onclose}
  onclick={(e) => {
    if (e.target === dialog) close(); // click on the backdrop
  }}>
  <div class="zt-panel">
    <div class="zt-head">
      <h2 id="zt-title">Table view</h2>
      <button type="button" class="zt-close" aria-label="Close the table" onclick={close}>×</button>
    </div>
    <div class="zt-filters" role="search">
      <label class="zt-field zt-field--grow">
        <span>Search</span>
        <input bind:this={search} type="search" bind:value={q} placeholder="Author, institution or DOI" />
      </label>
      <label class="zt-field">
        <span>Area</span>
        <select bind:value={area}>
          <option value="">All areas</option>
          {#each areas as a (a)}<option value={a}>{a}</option>{/each}
        </select>
      </label>
      <label class="zt-field">
        <span>Added</span>
        <select bind:value={quarter}>
          <option value="">All quarters</option>
          {#each quarters as qq (qq)}<option value={qq}>{quarterLabel(qq)}</option>{/each}
        </select>
      </label>
      <button type="button" class="zt-reset" onclick={reset} disabled={!q && !area && !quarter}>Reset</button>
    </div>
    <p class="zt-count" aria-live="polite">{rows.length} of {items.length} items</p>
    <div class="zt-scroll">
      <table>
        <caption class="visually-hidden">Items in my Zotero library: author, research area, quarter added, first-author institution and DOI</caption>
        <thead>
          <tr>
            {#each COLS as c (c.key)}
              <th scope="col" aria-sort={ariaSort(c.key)}>
                <button type="button" onclick={() => sortBy(c.key)}>
                  {c.label}<span class="zt-arrow" aria-hidden="true">{sortKey === c.key ? (sortDir === 1 ? '▲' : '▼') : '↕'}</span>
                </button>
              </th>
            {/each}
            <th scope="col">DOI</th>
          </tr>
        </thead>
        <tbody>
          {#each rows as r, n (`${r.doi ?? r.author}-${n}`)}
            <tr>
              <th scope="row">{r.author ?? 'Unknown author'}</th>
              <td>{r.area}</td>
              <td class="zt-nowrap">{quarterLabel(r.quarter)}</td>
              <td>{r.institution ?? '—'}</td>
              <td>{#if r.doi}<a href={`https://doi.org/${r.doi}`} target="_blank" rel="noopener noreferrer">{r.doi}</a>{:else}—{/if}</td>
            </tr>
          {:else}
            <tr><td colspan="5" class="zt-empty">No items match these filters.</td></tr>
          {/each}
        </tbody>
      </table>
    </div>
  </div>
</dialog>

<style>
  .zt-dialog {
    width: min(100% - 2rem, 44rem);
    max-height: min(100dvh - 4rem, 46rem);
    margin: 2rem auto auto;
    padding: 0;
    overflow: hidden; /* only the table scrolls */
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-2);
    background: var(--color-surface);
    color: var(--color-text);
  }
  @media (min-width: 64rem) {
    .zt-dialog {
      width: min(100% - 4rem, 64rem);
      max-height: min(100dvh - 4rem, 52rem);
    }
  }
  .zt-dialog::backdrop {
    background: rgb(20 21 24 / 0.45);
    backdrop-filter: blur(6px);
  }
  @media (prefers-reduced-motion: no-preference) {
    .zt-dialog[open]::backdrop {
      animation: zt-fade 0.18s ease-out;
    }
  }
  @keyframes zt-fade {
    from {
      backdrop-filter: blur(0);
      opacity: 0;
    }
  }
  .zt-panel {
    display: flex;
    flex-direction: column;
    max-height: inherit;
    font-family: var(--font-ui);
  }
  .zt-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: var(--space-3) var(--space-4) 0;
  }
  .zt-head h2 {
    margin: 0;
    font-size: var(--step-1);
  }
  .zt-close {
    min-width: 2.75rem;
    min-height: 2.75rem;
    border: 0;
    background: transparent;
    color: var(--color-muted);
    font-size: 1.4rem;
    cursor: pointer;
  }
  .zt-filters {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    gap: var(--space-2) var(--space-3);
    padding: var(--space-2) var(--space-4);
  }
  .zt-field {
    display: grid;
    gap: 2px;
    font-size: var(--step--1);
    color: var(--color-muted);
  }
  .zt-field--grow {
    flex: 1 1 14rem;
  }
  .zt-field input,
  .zt-field select {
    min-height: 2.75rem;
    padding: 0 var(--space-3);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-1);
    background: var(--color-bg);
    color: var(--color-text);
    font: inherit;
    font-size: var(--step-0);
  }
  .zt-field select {
    max-width: 16rem;
  }
  .zt-reset {
    min-height: 2.75rem;
    padding: 0 var(--space-3);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-1);
    background: transparent;
    color: var(--color-text);
    font: inherit;
    cursor: pointer;
  }
  .zt-reset:disabled {
    opacity: 0.5;
    cursor: default;
  }
  .zt-count {
    margin: 0;
    padding: 0 var(--space-4) var(--space-2);
    color: var(--color-muted);
    font-family: var(--font-mono);
    font-size: var(--step--1);
  }
  .zt-scroll {
    flex: 1;
    min-height: 0;
    overflow: auto;
    border-top: var(--border-width) solid var(--color-border);
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: var(--step--1);
  }
  thead th {
    position: sticky;
    top: 0;
    z-index: 1;
    background: var(--color-surface);
    box-shadow: inset 0 -1px 0 var(--color-border);
  }
  th,
  td {
    padding: var(--space-2) var(--space-3);
    text-align: start;
    vertical-align: top;
    border-bottom: var(--border-width) solid var(--color-border);
  }
  tbody th {
    font-weight: 600;
  }
  thead button {
    display: inline-flex;
    gap: var(--space-1);
    align-items: center;
    min-height: 2.25rem;
    padding: 0;
    border: 0;
    background: transparent;
    color: var(--color-text);
    font: inherit;
    font-weight: 600;
    cursor: pointer;
    text-align: start;
  }
  .zt-arrow {
    color: var(--color-muted);
    font-size: 0.75em;
  }
  .zt-nowrap {
    white-space: nowrap;
  }
  td a {
    overflow-wrap: anywhere;
  }
  .zt-empty {
    color: var(--color-muted);
    text-align: center;
  }
</style>
