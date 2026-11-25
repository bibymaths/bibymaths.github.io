<script lang="ts">
  /**
   * Dotted map with place markers, rendered at build time (no client JavaScript): a Svelte port of Magic UI's
   * DottedMap (magicui.design/docs/components/dotted-map; MIT License, Copyright (c) Magic UI), built on the same
   * library, svg-dotted-map (MIT, Copyright (c) 2025 Jesse Winton). As in Magic UI: odd rows are shifted by half a
   * step (stagger), and markers can pulse with two expanding rings (SVG <animate>, 1400 ms, the second 700 ms later).
   * Unlike Magic UI, the land dots are one <path> of zero-length round-capped segments instead of thousands of
   * <circle> elements (same look, a fraction of the HTML), and the rings are hidden for prefers-reduced-motion.
   * Every number in the SVG is a whole number (the geometry is computed at width × height and drawn at 10× that,
   * rounded; times in ms): the CV privacy scan (scripts/check_public_build.py) rejects some short decimal strings
   * on /portfolio/, and decimal coordinates contained them by chance.
   * Used on /portfolio/ (user, 2026-11-26).
   */
  import { createMap } from 'svg-dotted-map';

  type Place = { lat: number; lng: number; label: string };
  interface Props {
    places: Place[];
    /** lat/lng bounding box shown; defaults to the whole world */
    region?: { lat: { min: number; max: number }; lng: { min: number; max: number } };
    width?: number;
    height?: number;
    mapSamples?: number;
    dotRadius?: number;
    markerSize?: number;
    stagger?: boolean;
    pulse?: boolean;
    title: string;
  }
  let {
    places,
    region,
    width = 96,
    height = 48,
    // 4000: at 96 × 48 a denser sampling (5000–6000) skips every 8th–9th dot in a row (aliasing); 3500–4000 does not
    mapSamples = 4000,
    dotRadius = 0.18,
    markerSize = 0.6,
    stagger = true,
    pulse = true,
    title,
  }: Props = $props();

  const { points, addMarkers } = createMap({ width, height, mapSamples, radius: dotRadius, ...(region ? { region } : {}) });
  const markers = addMarkers(places.map((p) => ({ lat: p.lat, lng: p.lng, size: markerSize, label: p.label })));

  // Magic UI's stagger: row index per distinct y, and the smallest x gap within a row as the step
  const sorted = [...points].sort((a, b) => a.y - b.y || a.x - b.x);
  const rowOf = new Map<number, number>();
  let xStep = 0;
  for (let i = 0; i < sorted.length; i++) {
    const p = sorted[i];
    if (!rowOf.has(p.y)) rowOf.set(p.y, rowOf.size);
    const prev = sorted[i - 1];
    if (prev && prev.y === p.y) {
      const gap = p.x - prev.x;
      if (gap > 0 && (xStep === 0 || gap < xStep)) xStep = gap;
    }
  }
  xStep = xStep || 1;
  const shift = (y: number) => (stagger && (rowOf.get(y) ?? 0) % 2 === 1 ? xStep / 2 : 0);
  /** drawing scale: map units × 10, rounded, so the SVG holds whole numbers only */
  const S = 10;
  const n = (v: number) => Math.round(v * S);
  const dots = sorted.map((p) => `M${n(p.x + shift(p.y))} ${n(p.y)}h0`).join('');
  /** stroke widths and label size follow Magic UI's values for a 160-wide map, scaled to this width */
  const k = width / 160;
  const id = `dotted-map-${title.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`;
</script>

<svg class="dotted-map" viewBox={`0 0 ${n(width)} ${n(height)}`} role="img" aria-labelledby={id} preserveAspectRatio="xMidYMid meet">
  <title {id}>{title}</title>
  <path class="dotted-map__land" d={dots} stroke-width={n(dotRadius * 2)} />
  {#each markers as m (m.label)}
    {@const x = m.x + shift(m.y)}
    <g class="dotted-map__marker">
      {#if pulse}
        <g class="dotted-map__pulse" pointer-events="none">
          <circle cx={n(x)} cy={n(m.y)} r={n(markerSize)} fill="none" stroke-width={Math.max(1, n(0.35 * k))}>
            <animate attributeName="r" values={`${n(markerSize)};${n(markerSize * 2.8)}`} dur="1400ms" repeatCount="indefinite" />
            <animate attributeName="opacity" values="1;0" dur="1400ms" repeatCount="indefinite" />
          </circle>
          <circle cx={n(x)} cy={n(m.y)} r={n(markerSize)} fill="none" stroke-width={Math.max(1, n(0.3 * k))}>
            <animate attributeName="r" values={`${n(markerSize)};${n(markerSize * 2.8)}`} dur="1400ms" begin="700ms" repeatCount="indefinite" />
            <animate attributeName="opacity" values="1;0" dur="1400ms" begin="700ms" repeatCount="indefinite" />
          </circle>
        </g>
      {/if}
      <circle class="dotted-map__dot" cx={n(x)} cy={n(m.y)} r={n(markerSize)} />
      <text class="dotted-map__label" x={n(x + markerSize * 2.2)} y={n(m.y)} dominant-baseline="middle" font-size={n(3.2 * k)} stroke-width={n(0.8 * k)}>{m.label}</text>
    </g>
  {/each}
</svg>

<style>
  .dotted-map {
    display: block;
    width: 100%;
    height: auto;
  }
  .dotted-map__land {
    fill: none;
    stroke: var(--color-muted);
    stroke-linecap: round;
    opacity: 45%;
  }
  .dotted-map__dot {
    fill: var(--color-accent);
  }
  .dotted-map__pulse circle {
    stroke: var(--color-accent);
  }
  .dotted-map__label {
    fill: var(--color-text);
    font-family: var(--font-mono);
    paint-order: stroke;
    stroke: var(--color-bg);
    stroke-linejoin: round;
  }
  @media (prefers-reduced-motion: reduce) {
    .dotted-map__pulse {
      display: none;
    }
  }
</style>
