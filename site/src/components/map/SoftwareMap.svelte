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
   */
  import { Plot, DotX, GridX } from 'svelteplot';
  import type { SoftwarePoint } from '../../lib/software';
  import { STATUS_GROUPS } from '../../lib/taxonomy';

  interface Props {
    points: SoftwarePoint[];
    rows: string[];
    generatedAt: string | null;
  }
  let { points, rows, generatedAt }: Props = $props();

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

  let canvas: HTMLDivElement | undefined = $state();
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

<div class="map-frame">
  <div class="map-canvas" bind:this={canvas} style={`min-height: ${height + 42}px`}>
    {#if data.length > 0}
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
          fillOpacity={(d: Row) => ((d.commits12m ?? 0) > 0 ? 0.9 : 0.35)}
          stroke={{ value: (d: Row) => (d.archived ? 'var(--color-muted)' : 'var(--color-text)'), scale: null }}
          strokeWidth={(d: Row) => (d.archived ? 2.5 : 0.75)}
          strokeDasharray={(d: Row) => (d.archived ? '3 2' : 'none')}
          href={(d: Row) => d.href ?? undefined}
          dodgeY={{ anchor: 'middle', padding: 2 }}
          onmouseenter={enter}
          onmouseleave={leave} />
      </Plot>
    {/if}
    {#if hovered}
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
        {#if datum.latestRelease}<span>Release: {datum.latestRelease}</span>{/if}
        {#if datum.doi}<span>DOI: {datum.doi}</span>{/if}
      </div>
    {/if}
  </div>
</div>

<style>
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
