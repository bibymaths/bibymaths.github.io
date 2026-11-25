<script lang="ts">
  /**
   * Quick search for research tools (P3.3b). Island, hydrated with client:idle.
   * mode "dialog" (/software/): a search-styled button opens a modal <dialog> (showModal: background
   *   inert, Esc closes). "/" opens it unless focus is in a text field. Clicks on map stops
   *   (a[data-tool]) open it filtered to that project instead of navigating. Focus returns to the opener.
   *   "Expand" toggles a full-screen dialog; a summary cut off at two lines gets "Read more".
   * mode "filter" (/software/index/): input + method chips that only show/hide the server-rendered rows
   *   ([data-tool-row], [data-tool-group]); "/" focuses the input. Also wires the rows' copy buttons.
   * Data: /software/tools.json, emitted at build time from the projects collection (no runtime API).
   * Without JS nothing here is shown (html.js gate); the map stops and #anchors still work.
   */
  import { onMount, tick } from 'svelte';
  import { LINE_TOKEN, type ResearchTag } from '../../lib/taxonomy';

  interface Tool {
    id: string;
    title: string;
    status: string;
    summary: string;
    methods: string;
    tags: ResearchTag[];
    pypi?: string;
    doi?: string;
    docs?: string;
    detail_url?: string;
    repo?: string;
  }
  interface Props {
    mode: 'dialog' | 'filter';
    total: number;
    tags: readonly ResearchTag[];
    dataUrl?: string;
  }
  let { mode, total, tags, dataUrl = '/software/tools.json' }: Props = $props();

  let tools: Tool[] = $state([]);
  let ready = $state(false);
  let query = $state('');
  let tag: ResearchTag | null = $state(null);
  let only: string | null = $state(null); // one project, opened from a map stop
  let copied: string | null = $state(null);
  let dialog: HTMLDialogElement | undefined = $state();
  let input: HTMLInputElement | undefined = $state();
  let opener: HTMLElement | null = null;
  let full = $state(false); // full-screen dialog ("Expand")
  let list: HTMLUListElement | undefined = $state();
  let truncated: Set<string> = $state(new Set()); // summaries cut off at two lines
  let readMore: Set<string> = $state(new Set()); // summaries the reader expanded

  const words = $derived(query.toLowerCase().split(/\s+/).filter(Boolean));
  const results = $derived(
    tools.filter((t) => {
      if (only && t.id !== only) return false;
      if (tag && !t.tags.includes(tag)) return false;
      const hay = [t.id, t.title, t.status, t.summary, t.methods, t.tags.join(' '), t.pypi ?? ''].join(' ').toLowerCase();
      return words.every((w) => hay.includes(w));
    }),
  );
  const shown = $derived(ready ? results.length : total);

  // filter mode: show/hide the server-rendered rows and empty theme groups
  $effect(() => {
    if (mode !== 'filter' || !ready) return;
    const ids = new Set(results.map((t) => t.id));
    document.querySelectorAll<HTMLElement>('[data-tool-row]').forEach((row) => {
      row.hidden = !ids.has(row.dataset.toolRow ?? '');
    });
    document.querySelectorAll<HTMLElement>('[data-tool-group]').forEach((group) => {
      group.hidden = !group.querySelector('[data-tool-row]:not([hidden])');
    });
  });

  async function openDialog(from: HTMLElement | null, id: string | null = null) {
    if (!dialog || dialog.open) return;
    opener = from;
    only = id;
    if (id) {
      query = '';
      tag = null;
    }
    dialog.showModal();
    await tick();
    input?.focus();
  }
  function closeDialog() {
    dialog?.close();
  }
  function onDialogClose() {
    only = null;
    full = false;
    readMore = new Set();
    const back = opener;
    opener = null;
    back?.focus();
  }
  /** Which visible, still-clamped summaries are cut off (re-run when results or the dialog size change). */
  function measureSummaries() {
    if (!list) return;
    const next = new Set<string>();
    list.querySelectorAll<HTMLElement>('[data-summary]').forEach((el) => {
      const id = el.dataset.summary ?? '';
      if (!readMore.has(id) && el.scrollHeight > el.clientHeight + 1) next.add(id);
    });
    truncated = next;
  }
  function toggleReadMore(id: string) {
    const next = new Set(readMore);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    readMore = next;
  }
  $effect(() => {
    // re-measure after the visible results or the dialog size change
    void results;
    void full;
    tick().then(measureSummaries);
  });
  $effect(() => {
    if (!list) return;
    const ro = new ResizeObserver(() => measureSummaries());
    ro.observe(list);
    return () => ro.disconnect();
  });

  function toggleTag(t: ResearchTag) {
    tag = tag === t ? null : t;
    only = null;
  }

  async function copy(text: string, key: string) {
    try {
      await navigator.clipboard.writeText(text);
      copied = key;
      setTimeout(() => {
        if (copied === key) copied = null;
      }, 1600);
    } catch {
      copied = null;
    }
  }

  const isTextField = (el: Element | null) =>
    !!el && ((el as HTMLElement).isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName));

  onMount(() => {
    fetch(dataUrl)
      .then((r) => r.json())
      .then((data: Tool[]) => {
        tools = data;
        ready = true;
      })
      .catch(() => {
        ready = false;
      });

    const onKey = (e: KeyboardEvent) => {
      if (e.key !== '/' || e.metaKey || e.ctrlKey || e.altKey || isTextField(document.activeElement)) return;
      if (mode === 'dialog' && dialog?.open) return;
      e.preventDefault();
      if (mode === 'dialog') openDialog(document.activeElement as HTMLElement | null);
      else input?.focus();
    };
    const onClick = (e: MouseEvent) => {
      if (mode !== 'dialog' || !ready || e.defaultPrevented || e.button !== 0) return;
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; // let "open in new tab" work
      const stop = (e.target as Element | null)?.closest<HTMLAnchorElement>('a[data-tool]');
      if (!stop) return;
      e.preventDefault();
      openDialog(stop, stop.dataset.tool ?? null);
    };
    // index page: the rows' copy buttons are server-rendered hidden; show and wire them
    const copyButtons = mode === 'filter' ? [...document.querySelectorAll<HTMLButtonElement>('button[data-copy]')] : [];
    const onCopy = async (e: Event) => {
      const btn = e.currentTarget as HTMLButtonElement;
      try {
        await navigator.clipboard.writeText(btn.dataset.copy ?? '');
        btn.textContent = 'Copied';
        setTimeout(() => (btn.textContent = 'Copy'), 1600);
      } catch {
        /* clipboard unavailable: the command stays selectable as text */
      }
    };
    copyButtons.forEach((b) => {
      b.hidden = false;
      b.addEventListener('click', onCopy);
    });

    document.addEventListener('keydown', onKey);
    document.addEventListener('click', onClick);
    return () => {
      document.removeEventListener('keydown', onKey);
      document.removeEventListener('click', onClick);
      copyButtons.forEach((b) => b.removeEventListener('click', onCopy));
    };
  });
</script>

{#snippet chips()}
  <div class="qs-chips" role="group" aria-label="Filter by method or data context">
    {#each tags as t (t)}
      <button type="button" class="qs-chip" aria-pressed={tag === t} onclick={() => toggleTag(t)} style={`--c: var(${LINE_TOKEN[t]})`}>
        <span class="qs-chip__dot" aria-hidden="true"></span>{t}
      </button>
    {/each}
  </div>
{/snippet}

{#snippet searchIcon()}
  <svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"
    ><circle cx="11" cy="11" r="7" /><path d="m20 20-3.5-3.5" /></svg
  >
{/snippet}

{#if mode === 'dialog'}
  <button type="button" class="qs-trigger" aria-haspopup="dialog" disabled={!ready} onclick={(e) => openDialog(e.currentTarget)}>
    {@render searchIcon()}
    <span class="qs-trigger__text">Find, install or cite a tool…</span>
    <kbd>/</kbd>
  </button>

  <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
  <dialog
    bind:this={dialog}
    class="qs-dialog"
    class:qs-dialog--full={full}
    aria-labelledby="qs-title"
    onclose={onDialogClose}
    onclick={(e) => {
      if (e.target === dialog) closeDialog(); // click on the backdrop
    }}
  >
    <div class="qs-panel">
      <div class="qs-head">
        <h2 id="qs-title" class="visually-hidden">Find a research tool</h2>
        {@render searchIcon()}
        <label class="visually-hidden" for="qs-input">Search tools</label>
        <input
          id="qs-input"
          bind:this={input}
          bind:value={query}
          oninput={() => (only = null)}
          type="search"
          placeholder="Find, install or cite a tool…"
          autocomplete="off"
          spellcheck="false"
        />
        <button type="button" class="qs-close" onclick={closeDialog}>Close <kbd>Esc</kbd></button>
      </div>
      {@render chips()}
      {#if only}
        <p class="qs-only">
          Showing one tool from the map.
          <button type="button" onclick={() => ((only = null), input?.focus())}>Show all tools</button>
        </p>
      {/if}
      <ul class="qs-results" bind:this={list}>
        {#each results as t (t.id)}
          <li class="qs-result">
            <div class="qs-result__head">
              <code class="qs-result__id">{t.id}</code>
              <a class="qs-result__title" href={`/software/index/#${t.id}`}>{t.title}</a>
              <span class="qs-result__status">{t.status}</span>
            </div>
            <p class="qs-result__summary" class:qs-result__summary--open={readMore.has(t.id)} id={`qs-sum-${t.id}`} data-summary={t.id}>
              {t.summary}
            </p>
            {#if truncated.has(t.id) || readMore.has(t.id)}
              <button
                type="button"
                class="qs-more"
                aria-expanded={readMore.has(t.id)}
                aria-controls={`qs-sum-${t.id}`}
                onclick={() => toggleReadMore(t.id)}
              >
                {readMore.has(t.id) ? 'Show less' : 'Read more'}<span class="visually-hidden"> about {t.title}</span>
              </button>
            {/if}
            <div class="qs-result__links">
              {#if t.detail_url}<a href={t.detail_url}>Write-up</a>{/if}
              {#if t.docs}<a href={t.docs} target="_blank" rel="noopener noreferrer">Docs</a>{/if}
              {#if t.doi}<a href={`https://doi.org/${t.doi}`} target="_blank" rel="noopener noreferrer">Cite · DOI</a>{/if}
              {#if t.repo}<a href={t.repo} target="_blank" rel="noopener noreferrer">GitHub</a>{/if}
            </div>
            {#if t.pypi}
              <div class="qs-pip">
                <code>pip install {t.pypi}</code>
                <button type="button" onclick={() => copy(`pip install ${t.pypi}`, t.id)}>
                  {copied === t.id ? 'Copied' : 'Copy'}<span class="visually-hidden"> the pip install command for {t.title}</span>
                </button>
              </div>
            {/if}
          </li>
        {:else}
          <li class="qs-empty">No tool matches “{query}”.</li>
        {/each}
      </ul>
      <div class="qs-foot">
        <span aria-live="polite">{shown} of {total} tools</span>
        <button type="button" class="qs-expand" aria-pressed={full} onclick={() => (full = !full)}>
          {full ? 'Collapse' : 'Expand'}
        </button>
      </div>
    </div>
  </dialog>
{:else}
  <div class="qs-filter">
    <div class="qs-head qs-head--inline">
      {@render searchIcon()}
      <label class="visually-hidden" for="qs-filter-input">Filter tools</label>
      <input
        id="qs-filter-input"
        bind:this={input}
        bind:value={query}
        type="search"
        placeholder="Find, install or cite a tool…"
        autocomplete="off"
        spellcheck="false"
      />
      <kbd>/</kbd>
    </div>
    {@render chips()}
    <p class="qs-count" aria-live="polite">{shown} of {total} tools</p>
  </div>
{/if}

<style>
  :global(html:not(.js)) .qs-trigger,
  :global(html:not(.js)) .qs-filter {
    display: none;
  }

  kbd {
    padding: 0 0.4em;
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-1);
    font-family: var(--font-code);
    font-size: 0.75rem;
    color: var(--color-muted);
  }

  .qs-trigger {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    width: min(100%, 34rem);
    min-height: 2.75rem;
    padding: var(--space-2) var(--space-4);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-pill);
    background: var(--color-surface);
    color: var(--color-muted);
    font: inherit;
    text-align: start;
    cursor: pointer;
  }
  .qs-trigger:hover:not(:disabled) {
    border-color: var(--color-accent);
    color: var(--color-text);
  }
  .qs-trigger:disabled {
    cursor: progress;
  }
  .qs-trigger__text {
    flex: 1;
  }

  .qs-dialog {
    width: min(100% - 2rem, 44rem);
    max-height: min(100dvh - 4rem, 46rem);
    margin: 2rem auto auto;
    padding: 0;
    overflow: hidden; /* only the results list scrolls */
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-2);
    background: var(--color-surface);
    color: var(--color-text);
  }
  /* wider on big screens */
  @media (min-width: 64rem) {
    .qs-dialog {
      width: min(100% - 4rem, 64rem);
      max-height: min(100dvh - 4rem, 52rem);
    }
  }
  /* "Expand": full screen */
  .qs-dialog.qs-dialog--full {
    width: calc(100% - 2rem);
    height: calc(100dvh - 2rem);
    max-height: calc(100dvh - 2rem);
    margin: 1rem auto;
  }
  .qs-dialog--full .qs-panel {
    height: 100%;
  }
  .qs-dialog::backdrop {
    background: rgb(20 21 24 / 0.45);
    backdrop-filter: blur(6px);
  }
  @media (prefers-reduced-motion: no-preference) {
    .qs-dialog[open]::backdrop {
      animation: qs-fade 0.18s ease-out;
    }
  }
  @keyframes qs-fade {
    from {
      backdrop-filter: blur(0);
      opacity: 0;
    }
  }
  .qs-panel {
    display: flex;
    flex-direction: column;
    max-height: inherit;
    font-family: var(--font-ui);
  }

  .qs-head {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-3) var(--space-4);
    border-bottom: var(--border-width) solid var(--color-border);
    color: var(--color-muted);
  }
  .qs-head--inline {
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-pill);
    background: var(--color-surface);
  }
  .qs-head input {
    flex: 1 1 0;
    width: 0;
    min-width: 0;
    min-height: 2.75rem;
    border: 0;
    background: transparent;
    color: var(--color-text);
    font: inherit;
    font-size: var(--step-1);
  }
  .qs-head input:focus-visible {
    outline: none; /* the box shows focus instead */
  }
  .qs-head:focus-within {
    box-shadow: inset 0 0 0 2px var(--color-focus);
  }
  .qs-head--inline:focus-within {
    box-shadow: 0 0 0 3px var(--color-focus);
  }
  .qs-close {
    display: inline-flex;
    align-items: center;
    gap: var(--space-2);
    min-height: 2.75rem;
    padding-inline: var(--space-3);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-1);
    background: transparent;
    color: var(--color-muted);
    font: inherit;
    font-size: var(--step--1);
    cursor: pointer;
  }

  .qs-chips {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-4);
  }
  .qs-filter .qs-chips {
    padding-inline: 0;
  }
  .qs-chip {
    display: inline-flex;
    align-items: center;
    gap: var(--space-2);
    min-height: 2.75rem;
    padding-inline: var(--space-3);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-pill);
    background: transparent;
    color: var(--color-text);
    font-family: var(--font-code);
    font-size: 0.8125rem;
    cursor: pointer;
  }
  .qs-chip__dot {
    width: 0.65rem;
    height: 0.65rem;
    border-radius: 50%;
    background: var(--c);
  }
  .qs-chip[aria-pressed='true'] {
    border-color: var(--c);
    box-shadow: inset 0 0 0 1px var(--c);
    font-weight: 700;
  }

  .qs-only {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: var(--space-3);
    margin: 0;
    padding: 0 var(--space-4) var(--space-2);
    color: var(--color-muted);
    font-size: var(--step--1);
  }
  .qs-only button {
    min-height: 2.75rem;
    border: 0;
    background: none;
    color: var(--color-accent);
    font: inherit;
    text-decoration: underline;
    cursor: pointer;
  }

  .qs-results {
    flex: 1;
    overflow-y: auto;
    margin: 0;
    padding: 0 var(--space-4);
    list-style: none;
  }
  .qs-result {
    padding-block: var(--space-4);
    border-top: var(--border-width) solid var(--color-border);
  }
  .qs-result__head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: var(--space-1) var(--space-3);
  }
  .qs-result__id {
    font-family: var(--font-code);
    font-size: 0.8125rem;
    color: var(--color-muted);
  }
  .qs-result__title {
    font-family: var(--font-display);
    font-weight: 600;
    font-size: var(--step-1);
    color: var(--color-text);
  }
  .qs-result__status {
    font-family: var(--font-code);
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--color-muted);
  }
  .qs-result__summary {
    display: -webkit-box;
    margin: var(--space-2) 0 0;
    overflow: hidden;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    -webkit-box-orient: vertical;
    color: var(--color-muted);
  }
  .qs-result__summary--open {
    display: block;
    -webkit-line-clamp: unset;
    line-clamp: none;
  }
  .qs-more,
  .qs-expand {
    min-height: 2.75rem;
    padding-inline: var(--space-3);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-1);
    background: transparent;
    color: var(--color-text);
    font: inherit;
    font-size: var(--step--1);
    cursor: pointer;
  }
  .qs-more {
    padding-inline: 0;
    border: 0;
    color: var(--color-accent);
    text-decoration: underline;
    text-underline-offset: 0.18em;
  }
  .qs-expand[aria-pressed='true'] {
    border-color: var(--color-accent);
  }
  .qs-result__links {
    display: flex;
    flex-wrap: wrap;
    gap: 0 var(--space-4);
  }
  .qs-result__links a {
    display: inline-flex;
    align-items: center;
    min-height: 2.75rem;
  }
  .qs-pip {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    max-width: 100%;
  }
  .qs-pip code {
    overflow-x: auto;
    padding: var(--space-1) var(--space-3);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-1);
    font-family: var(--font-code);
    font-size: 0.8125rem;
    white-space: nowrap;
  }
  .qs-pip button {
    min-height: 2.75rem;
    padding-inline: var(--space-3);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-1);
    background: transparent;
    color: var(--color-text);
    font: inherit;
    font-size: var(--step--1);
    cursor: pointer;
  }
  .qs-empty {
    padding-block: var(--space-5);
    color: var(--color-muted);
  }
  .qs-foot {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: var(--space-2) var(--space-4);
    padding: var(--space-2) var(--space-4);
    border-top: var(--border-width) solid var(--color-border);
    color: var(--color-muted);
    font-size: var(--step--1);
  }

  .qs-filter {
    display: grid;
    grid-template-columns: minmax(0, 1fr); /* let the row shrink below the input's intrinsic width */
    gap: var(--space-2);
  }
  .qs-count {
    margin: 0;
    color: var(--color-muted);
    font-size: var(--step--1);
  }
</style>
