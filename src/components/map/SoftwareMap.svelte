<script lang="ts">
  /**
   * Research-software map with svelteplot (P4.4), chosen by the user over the Observable Plot reference
   * (SoftwareMapPlot.svelte, kept as the fallback; D-10). Same props, same data (src/lib/software.ts), same encodings
   * (SOFTWARE-MAP-SPEC.md): rows = fy facets in THEMES order, x = UTC month, dodge within each row,
   * r = sqrt(stars) 4–18 px, fill = status group (--map-1…4, legend), opacity = recent activity,
   * archived = thicker muted DASHED ring (svelteplot has a per-point strokeDasharray), link = href,
   * pointer tooltip. API checked against the installed svelteplot 0.14.2 (dist/*.d.ts): Plot,
   * DotX (a Dot with a constant y, so dodgeY can place the dots; Dot itself requires a y channel),
   * with dodgeY, fy, r, href, strokeDasharray, onmouseenter/onmouseleave; GridX.
   * Two additions the Observable Plot version does not need (svelteplot 0.14.2 limits):
   * - tooltip from the Dot's own mouse events (HTMLTooltip searches x/y and cannot see dodged positions);
   * - accessible names: svelteplot labels every linked mark "link" and does not render `title`, so a
   *   MutationObserver names each SVG link from the point with the same href (hrefs are unique per point).
   * Rendered on the client (client:visible); SoftwareList.astro carries the same data as HTML.
   *
   * Second view, "Lines of code" (user request after P4.4): a mirrored streamgraph of lines added (above the
   * centre line) and deleted (below) per month, from the snapshot's code_frequency (streams from
   * src/lib/software.ts). AreaY with stack { offset: 'diverging', order: 'inside-out' }, curve monotone-x,
   * coloured by domain. A segmented control (aria-pressed) switches the views; both share the year axis and the
   * height, and the switch scales the old view into and the new one out of the centre line (no motion with
   * prefers-reduced-motion). `streamGroup` picks one stream per domain or per project.
   */
  import { Plot, DotX, GridX, AreaY, RuleY } from 'svelteplot';
  import { cubicOut } from 'svelte/easing';
  import type { SoftwareMapData, SoftwarePoint } from '../../lib/software';
  import { formatBytes } from '../../lib/format';
  import { STATUS_GROUPS } from '../../lib/taxonomy';

  interface Props {
    points: SoftwarePoint[];
    rows: string[];
    generatedAt: string | null;
    streams: SoftwareMapData['streams'];
    /** one stream per domain (default) or per project */
    streamGroup?: 'domain' | 'project';
    /** y scale of the streamgraph: linear, or symlog (compresses the few data-heavy months; axis shows true values) */
    streamScale?: 'linear' | 'symlog';
  }
  let { points, rows, generatedAt, streams, streamGroup = 'domain', streamScale = 'linear' }: Props = $props();

  const ROW_HEIGHT = 76;
  const COLORS = ['var(--map-1)', 'var(--map-2)', 'var(--map-3)', 'var(--map-4)'];
  const DAY = 86_400_000;
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  type Row = SoftwarePoint & { when: Date; radius: number };
  const data: Row[] = $derived(points.map((p) => ({ ...p, when: new Date(p.date), radius: p.stars ?? 0 })));
  const domainX = $derived.by(() => {
    const times = data.map((d) => d.when.getTime());
    const end = generatedAt ? new Date(generatedAt).getTime() : Math.max(...times);
    return [new Date(Math.min(...times) - 92 * DAY), new Date(end + 92 * DAY)];
  });
  const maxStars = $derived(Math.max(1, ...data.map((d) => d.radius)));
  const height = $derived(rows.length * ROW_HEIGHT + 48);

  // ---- view switch + lines-of-code streamgraph ----
  let view: 'projects' | 'lines' = $state('projects');
  /** domain colours, in THEMES order (existing AA line tokens; Earlier work in the muted map grey) */
  const DOMAIN_COLORS = ['var(--line-ode)', 'var(--line-net)', 'var(--line-prot)', 'var(--line-opt)', 'var(--map-4)'];
  type SRow = { when: Date; key: string; label: string; row: string; value: number; series: string };
  const streamRows: SRow[] = $derived(
    (streamGroup === 'project' ? streams.byProject : streams.byDomain).flatMap((r) => [
      { when: new Date(r.date), key: r.key, label: r.label, row: r.row, value: r.added, series: `${r.key}|added` },
      { when: new Date(r.date), key: r.key, label: r.label, row: r.row, value: -r.deleted, series: `${r.key}|deleted` },
    ]),
  );
  const compact = (v: number) => {
    const a = Math.abs(v);
    return a >= 1e6 ? `${+(a / 1e6).toFixed(1)}M` : a >= 1e3 ? `${Math.round(a / 1e3)}k` : String(a);
  };
  const reduceMotion = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  /** scale into / out of the centre line with a fade */
  function grow(_node: Element, { duration = 420 } = {}) {
    return {
      duration: reduceMotion ? 0 : duration,
      easing: cubicOut,
      css: (t: number) => `opacity: ${t}; transform: scaleY(${0.12 + 0.88 * t});`,
    };
  }

  // stream tooltip: project, domain, month under the pointer, and that month's exact counts (from the data)
  const nf = new Intl.NumberFormat('en-US');
  const streamIndex = $derived(
    new Map((streamGroup === 'project' ? streams.byProject : streams.byDomain).map((r) => [`${r.key}|${r.date}`, r])),
  );
  let streamTip: { label: string; row: string; month: string; added: number; deleted: number } | null = $state(null);
  function streamMove(event: Event & { currentTarget: SVGPathElement }, d: SRow) {
    if (!canvas) return;
    const e = event as unknown as MouseEvent & { dataX?: unknown };
    const box = canvas.getBoundingClientRect();
    tipPos = { x: e.clientX - box.left, y: e.clientY - box.top - 10 };
    const t = e.dataX instanceof Date ? e.dataX : new Date(Number(e.dataX));
    if (Number.isNaN(t.getTime())) return;
    const m = new Date(Date.UTC(t.getUTCFullYear(), t.getUTCMonth() + (t.getUTCDate() > 15 ? 1 : 0), 1));
    const date = `${m.getUTCFullYear()}-${String(m.getUTCMonth() + 1).padStart(2, '0')}-01`;
    const r = streamIndex.get(`${d.key}|${date}`);
    streamTip = { label: d.label, row: d.row, month: month(date) ?? '', added: r?.added ?? 0, deleted: r?.deleted ?? 0 };
  }
  const streamLeave = () => (streamTip = null);

  let canvas: HTMLDivElement | undefined = $state();
  // Draw only in the browser: svelteplot cannot lay out dodge/time scales on the server (the server-rendered SVG
  // piled every circle at the left edge). Without JS, the table below carries the data (P4.5).
  let mounted = $state(false);
  $effect(() => {
    mounted = true;
  });
  let hovered: Row | null = $state(null);
  let tipPos = $state({ x: 0, y: 0 });

  function enter(event: Event & { currentTarget: SVGPathElement }, d: Row) {
    if (!canvas) return;
    const box = canvas.getBoundingClientRect();
    const r = event.currentTarget.getBoundingClientRect();
    tipPos = { x: r.left + r.width / 2 - box.left, y: r.top - box.top };
    hovered = d;
  }
  const leave = () => (hovered = null);

  const label = (d: Row) =>
    `${d.title}, ${d.row}, ${d.dateSource === 'started' ? 'started' : 'created'} ${month(d.date)}` +
    (d.stars !== null ? `, ${d.stars} stars` : '');

  // name the SVG links (svelteplot renders aria-label="link"; links come in facet/dodge order, not data order):
  // match by href, and only for an href that belongs to exactly one point
  $effect(() => {
    if (!canvas) return;
    const byHref = new Map<string, Row | null>();
    for (const d of data) if (d.href) byHref.set(d.href, byHref.has(d.href) ? null : d);
    const apply = () => {
      for (const a of canvas!.querySelectorAll('svg a')) {
        const d = byHref.get(a.getAttribute('href') ?? '');
        if (d && a.getAttribute('aria-label') !== label(d)) a.setAttribute('aria-label', label(d));
      }
    };
    apply();
    const mo = new MutationObserver(apply);
    mo.observe(canvas, { childList: true, subtree: true });
    return () => mo.disconnect();
  });

  const month = (iso: string | null) => {
    if (!iso) return null;
    const d = new Date(iso);
    return `${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
  };
</script>

<div class="map-switch" role="group" aria-label="Map view">
  <button type="button" aria-pressed={view === 'projects'} onclick={() => (view = 'projects')}>Projects</button>
  <button type="button" aria-pressed={view === 'lines'} onclick={() => (view = 'lines')} disabled={streamRows.length === 0}>Lines of code</button>
</div>
<p id="software-map-desc" class="visually-hidden">
  {view === 'projects'
    ? 'The same data is in the table below the map: "Research software, by domain and start date".'
    : 'The same data is in the table below the map: "Lines of code, table view".'}
</p>
<div
  class="map-frame"
  role="figure"
  aria-label={view === 'projects'
    ? 'Research software map: projects by domain and start date'
    : 'Lines of code: lines added and deleted per month for each project'}
  aria-describedby="software-map-desc">
  <div class="map-canvas" bind:this={canvas} style={`min-height: ${height + 42}px`}>
    <div class="map-views">
    {#if !mounted}
      <!-- server render and no-JS: nothing here; the table below the map has the same data -->
    {:else if view === 'projects' && data.length > 0}
      <div class="map-view" in:grow out:grow>
      <Plot
        {height}
        marginLeft={190}
        marginRight={20}
        marginTop={8}
        marginBottom={32}
        x={{ type: 'utc', domain: domainX, interval: 'year', tickFormat: (d) => String(new Date(d as Date).getUTCFullYear()), label: false }}
        y={{ axis: false }}
        fy={{ domain: rows, axis: 'left', label: false, tickFormat: (d) => String(d).toUpperCase(), axisOptions: { textAnchor: 'end' } }}
        r={{ type: 'sqrt', domain: [0, maxStars], range: [4, 18] }}
        color={{ domain: [...STATUS_GROUPS], scheme: COLORS, legend: true }}>
        <GridX strokeOpacity={0.15} />
        <DotX
          {data}
          x="when"
          fy="row"
          r="radius"
          fill="statusGroup"
          fillOpacity={{ value: (d: Row) => ((d.commits12m ?? 0) > 0 ? 0.9 : 0.35), scale: null }} // literal values: svelteplot otherwise maps fillOpacity through its opacity scale (P4.fix-1)
          stroke={{ value: (d: Row) => (d.archived ? 'var(--color-muted)' : 'var(--color-text)'), scale: null }}
          strokeWidth={(d: Row) => (d.archived ? 2.5 : 0.75)}
          strokeDasharray={(d: Row) => (d.archived ? '3 2' : 'none')}
          href={(d: Row) => d.href ?? undefined}
          dodgeY={{ anchor: 'middle', padding: 2 }}
          onmouseenter={enter}
          onmouseleave={leave} />
      </Plot>
      </div>
    {:else if view === 'lines'}
      <div class="map-view map-view--lines" in:grow out:grow>
        <Plot
          {height}
          marginLeft={190}
          marginRight={20}
          marginTop={8}
          marginBottom={32}
          x={{ type: 'utc', domain: domainX, interval: 'year', tickFormat: (d) => String(new Date(d as Date).getUTCFullYear()), label: false }}
          y={streamScale === 'symlog'
            ? { type: 'symlog', constant: 1000, grid: true, ticks: [-1e7, -1e6, -1e5, -1e4, 0, 1e4, 1e5, 1e6, 1e7], tickFormat: (d) => compact(Number(d)), label: false }
            : { grid: true, tickSpacing: 40, tickFormat: (d) => compact(Number(d)), label: false }}
          color={{ domain: rows, scheme: DOMAIN_COLORS, legend: true }}>
          <GridX strokeOpacity={0.15} />
          <AreaY
            data={streamRows}
            x="when"
            y="value"
            z="series"
            fill="row"
            fillOpacity={{ value: (d: SRow) => (d.series.endsWith('|deleted') ? 0.55 : 0.9), scale: null }} // literal, by series (an area takes its first row's value, often a zero month): added 0.9, deleted 0.55 (P4.fix-3)
            stroke={{ value: () => 'var(--color-surface)', scale: null }}
            strokeWidth={streamGroup === 'project' ? 0.75 : 0.5}
            curve="monotone-x"
            stack={{ offset: 'diverging', order: 'inside-out' }}
            onmousemove={streamMove}
            onmouseleave={streamLeave} />
          <RuleY data={[0]} stroke={{ value: () => 'var(--color-text)', scale: null }} strokeOpacity={0.5} />
        </Plot>
        <span class="lines-tag lines-tag--up" aria-hidden="true">Lines added ↑</span>
        <span class="lines-tag lines-tag--down" aria-hidden="true">Lines deleted ↓</span>
        <p class="lines-caption">
          Lines added (above the line) and deleted (below) per month on each repository's default branch, from the
          project's start date. GitHub counts every file, including data, notebooks and generated files. Symlog scale:
          the axis shows true values, but areas are not proportional to them.
        </p>
      </div>
    {/if}
    </div>
    {#if streamTip && view === 'lines'}
      <div class="map-tip" style={`left: ${tipPos.x}px; top: ${tipPos.y}px`} aria-hidden="true">
        <strong>{streamTip.label}</strong>
        <span>{streamTip.row} · {streamTip.month}</span>
        <span>+{nf.format(streamTip.added)} added</span>
        <span>−{nf.format(streamTip.deleted)} deleted</span>
        <span>Net {streamTip.added - streamTip.deleted >= 0 ? '+' : '−'}{nf.format(Math.abs(streamTip.added - streamTip.deleted))}</span>
      </div>
    {/if}
    {#if hovered && view === 'projects'}
      {@const datum = hovered}
      <div class="map-tip" style={`left: ${tipPos.x}px; top: ${tipPos.y}px`} aria-hidden="true">
        <strong>{datum.title}</strong>
        <span>{datum.row}</span>
        <span>{month(datum.date)} ({datum.dateSource === 'started' ? 'started' : 'repo created'})</span>
        {#if datum.stars !== null}<span>★ {datum.stars}</span>{/if}
        {#if datum.commitsTotal !== null}<span>Commits: {datum.commitsTotal}</span>{/if}
        {#if datum.commits12m !== null}<span>Commits, 12 mo: {datum.commits12m}</span>{/if}
        {#if datum.lastPush}<span>Last push: {month(datum.lastPush)}</span>{/if}
        {#if datum.language}<span>Language: {datum.language}</span>{/if}
        {#if datum.codeBytes !== null}
          <span>Code: {datum.languages.slice(0, 3).map((l) => `${l.name} ${formatBytes(l.bytes)}`).join(' · ')}{datum.languages.length > 3 ? ` +${datum.languages.length - 3} more` : ''}</span>
        {/if}
        {#if datum.latestRelease}<span>Release: {datum.latestRelease}</span>{/if}
        {#if datum.doi}<span>DOI: {datum.doi}</span>{/if}
      </div>
    {/if}
  </div>
</div>

<style>
  .map-switch {
    display: inline-flex;
    margin-block-end: var(--space-3);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-pill);
    background: var(--color-surface);
    padding: 3px;
  }
  .map-switch button {
    min-height: 2.5rem;
    padding: var(--space-1) var(--space-4);
    border: 0;
    border-radius: var(--radius-pill);
    background: transparent;
    color: var(--color-muted);
    font: inherit;
    font-family: var(--font-mono);
    font-size: var(--step--1);
    cursor: pointer;
    transition: background-color 0.2s ease, color 0.2s ease;
  }
  .map-switch button[aria-pressed='true'] {
    background: var(--color-text);
    color: var(--color-bg);
  }
  .map-switch button:disabled {
    cursor: not-allowed;
    opacity: 0.5;
  }
  :global(html:not(.js)) .map-switch {
    display: none;
  }
  .map-views {
    display: grid; /* both views share one cell, so the switch cross-fades in place */
  }
  .map-view {
    grid-area: 1 / 1;
    position: relative;
    transform-origin: 50% 46%;
  }
  .lines-tag {
    position: absolute;
    left: 0;
    color: var(--color-muted);
    font-size: 11px;
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }
  .lines-tag--up {
    top: 30%;
  }
  .lines-tag--down {
    top: 62%;
  }
  .lines-caption {
    max-width: var(--measure);
    margin: var(--space-2) 0 0;
    color: var(--color-muted);
    font-family: var(--font-ui);
    font-size: var(--step--1);
  }
  .map-view--lines :global(path.area) {
    cursor: crosshair;
  }
  @media (prefers-reduced-motion: reduce) {
    .map-switch button {
      transition: none;
    }
  }
  .map-frame {
    overflow-x: auto;
    overscroll-behavior-x: contain;
  }
  .map-canvas {
    position: relative;
    min-width: 600px; /* MIN_WIDTH: below it the frame scrolls (SOFTWARE-MAP-SPEC "Behaviour") */
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--color-text);
  }
  :global(html:not(.js)) .map-canvas {
    min-height: 0 !important;
  }
  .map-canvas :global(svg) {
    overflow: visible;
  }
  .map-canvas :global(a:focus-visible circle),
  .map-canvas :global(a:focus-visible path) {
    outline: 3px solid var(--color-focus);
  }
  .map-tip {
    position: absolute;
    z-index: 5;
    transform: translate(-50%, calc(-100% - 8px));
    pointer-events: none;
    display: grid;
    gap: 2px;
    padding: var(--space-2) var(--space-3);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-1);
    background: var(--color-surface);
    color: var(--color-text);
    font-family: var(--font-ui);
    font-size: 0.75rem;
    white-space: nowrap;
    box-shadow: 0 2px 8px color-mix(in srgb, var(--color-text) 15%, transparent);
  }
</style>
