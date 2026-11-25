<script lang="ts">
  /**
   * Research-software map — REFERENCE implementation with Observable Plot.
   * Spec: docs/migration/SOFTWARE-MAP-SPEC.md. Data: src/lib/software.ts.
   * Phase 4 builds SoftwareMap.svelte with svelteplot against the same props and compares (D-10).
   * Rendered on the client only (island); SoftwareList.astro carries the same data as HTML.
   */
  import * as Plot from '@observablehq/plot';
  import type { SoftwarePoint } from '../../lib/software';
  import { STATUS_GROUPS } from '../../lib/taxonomy';

  interface Props {
    points: SoftwarePoint[];
    rows: string[];
    generatedAt: string | null;
  }
  let { points, rows, generatedAt }: Props = $props();

  const MIN_WIDTH = 600;
  const ROW_HEIGHT = 76;
  const COLORS = ['var(--map-1)', 'var(--map-2)', 'var(--map-3)', 'var(--map-4)'];
  const DAY = 86_400_000;
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  let frame: HTMLDivElement | undefined = $state();
  let width = $state(0);

  const month = (iso: string | null) => {
    if (!iso) return undefined;
    const d = new Date(iso);
    return `${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
  };
  const orUndef = (v: string | number | null) => (v === null ? undefined : v);

  function draw(w: number): HTMLElement | SVGSVGElement {
    const data = points.map((p) => ({ ...p, when: new Date(p.date), radius: p.stars ?? 0 }));
    const times = data.map((d) => d.when.getTime());
    const end = generatedAt ? new Date(generatedAt).getTime() : Math.max(...times);
    const start = Math.min(...times);
    const maxStars = Math.max(1, ...data.map((d) => d.radius));

    return Plot.plot({
      width: w,
      height: rows.length * ROW_HEIGHT + 48,
      marginLeft: 190,
      marginRight: 20,
      marginTop: 8,
      marginBottom: 32,
      style: {
        background: 'transparent',
        color: 'var(--color-text)',
        fontFamily: 'var(--font-mono)',
        fontSize: '11px',
      },
      ariaLabel: 'Research software map: projects by domain and start date',
      ariaDescription: 'The same information is available in the table below the map.',
      x: {
        type: 'utc',
        domain: [new Date(start - 92 * DAY), new Date(end + 92 * DAY)],
        ticks: 'year',
        tickFormat: '%Y',
        label: null,
        grid: true,
      },
      fy: { domain: rows, label: null, axis: 'left', padding: 0.1, tickFormat: (d: string) => d.toUpperCase() },
      r: { type: 'sqrt', domain: [0, maxStars], range: [4, 18] },
      color: { domain: [...STATUS_GROUPS], range: COLORS, legend: true },
      marks: [
        Plot.frame({ anchor: 'bottom', strokeOpacity: 0.15 }),
        Plot.dot(
          data,
          Plot.dodgeY({
            anchor: 'middle',
            padding: 2,
            x: 'when',
            fy: 'row',
            r: 'radius',
            fill: 'statusGroup',
            fillOpacity: (d: SoftwarePoint) => ((d.commits12m ?? 0) > 0 ? 0.9 : 0.35),
            // archived: thicker muted ring (a per-point dashed ring is not a Plot channel)
            stroke: (d: SoftwarePoint) => (d.archived ? 'var(--color-muted)' : 'var(--color-text)'),
            strokeWidth: (d: SoftwarePoint) => (d.archived ? 2.5 : 0.75),
            href: (d: SoftwarePoint) => orUndef(d.href),
            ariaLabel: (d: SoftwarePoint) =>
              `${d.title}, ${d.row}, ${d.dateSource === 'started' ? 'started' : 'created'} ${month(d.date)}` +
              (d.stars !== null ? `, ${d.stars} stars` : ''),
            channels: {
              Project: 'title',
              [`Date`]: (d: SoftwarePoint) => `${month(d.date)} (${d.dateSource === 'started' ? 'started' : 'repo created'})`,
              Stars: (d: SoftwarePoint) => orUndef(d.stars),
              Commits: (d: SoftwarePoint) => orUndef(d.commitsTotal),
              'Commits, 12 mo': (d: SoftwarePoint) => orUndef(d.commits12m),
              'Last push': (d: SoftwarePoint) => month(d.lastPush),
              Language: (d: SoftwarePoint) => orUndef(d.language),
              Release: (d: SoftwarePoint) => orUndef(d.latestRelease),
              DOI: (d: SoftwarePoint) => orUndef(d.doi),
            },
            tip: {
              format: {
                x: false,
                fy: false,
                r: false,
                fill: true,
                fillOpacity: false,
                stroke: false,
                strokeWidth: false,
              },
            },
          }),
        ),
      ],
    });
  }

  $effect(() => {
    if (!frame) return;
    const observer = new ResizeObserver((entries) => {
      width = Math.floor(entries[0].contentRect.width);
    });
    observer.observe(frame);
    return () => observer.disconnect();
  });

  $effect(() => {
    const target = frame?.querySelector('.map-canvas');
    if (!target || width === 0 || points.length === 0) return;
    const chart = draw(Math.max(MIN_WIDTH, width));
    target.replaceChildren(chart);
    return () => chart.remove();
  });
</script>

<div class="map-frame" bind:this={frame}>
  <div class="map-canvas" style={`min-height: ${rows.length * ROW_HEIGHT + 90}px`}></div>
</div>

<style>
  .map-frame {
    overflow-x: auto;
    overscroll-behavior-x: contain;
  }
  /* the min-height only reserves room for the chart drawn by JS (no layout shift); without JS
     (no html.js, set before first paint) there is no chart, so no empty gap above the table */
  :global(html:not(.js)) .map-canvas {
    min-height: 0 !important;
  }
  .map-canvas :global(svg) {
    overflow: visible;
    /* Plot's own style shrinks the SVG to max-width: 100%; keep the 600 px minimum drawing width and let
       .map-frame scroll instead (SOFTWARE-MAP-SPEC "Behaviour") */
    max-width: none;
  }
  /* Plot wraps chart + legend in a <figure>: drop the browser's default 40 px side margins */
  .map-canvas :global(figure) {
    margin: 0;
  }
  .map-canvas :global(a:focus-visible circle) {
    outline: 3px solid var(--color-focus);
  }
</style>
