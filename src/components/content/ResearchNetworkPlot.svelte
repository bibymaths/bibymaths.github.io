<script lang="ts">
  /**
   * The research-connections graph drawn with svelteplot (user request, D-35). Rendered at build time
   * by ResearchNetwork.astro (no client directive, so no JavaScript ships). Coordinates come from the
   * wrapper's layout; both axes are hidden and the y scale runs downwards like SVG. Colours are channel
   * objects with `scale: null` (svelteplot's way to bypass the colour scale); a plain string would be read
   * as a field name and mapped through the scale.
   * Decorative for
   * assistive technology: the wrapper's text view carries the same facts.
   */
  import { Plot, Link, Dot, Image, Text } from 'svelteplot';

  interface NetNode {
    id: string;
    x: number;
    y: number;
    name: string;
    /** second line under the name: the centre's role, or "label · period" for a person */
    note: string;
    initials: string;
  }
  interface Props {
    box: { x: number; y: number; w: number; h: number };
    center: NetNode & { image?: string };
    people: NetNode[];
    edges: Array<{ x1: number; y1: number; x2: number; y2: number }>;
  }
  let { box, center, people, edges }: Props = $props();
</script>

<div class="network-plot" aria-hidden="true">
  <!-- no width: at build time svelteplot lays out on its default 500-unit canvas; the wrapper's box is
       500 units wide, so one unit is one pixel -->
  <Plot
    height={box.h}
    margin={0}
    inset={0}
    x={{ domain: [box.x, box.x + box.w], axis: false }}
    y={{ domain: [box.y, box.y + box.h], reverse: true, axis: false }}>
    <Link data={edges} x1="x1" y1="y1" x2="x2" y2="y2" stroke={{ value: () => 'var(--color-border)', scale: null }} strokeWidth={2} />
    <Dot data={[center]} x="x" y="y" r={48} fill={{ value: () => 'var(--color-bg)', scale: null }} stroke={{ value: () => 'var(--color-accent)', scale: null }} strokeWidth={3} />
    <Dot data={people} x="x" y="y" r={32} fill={{ value: () => 'var(--color-bg)', scale: null }} stroke={{ value: () => 'var(--color-accent)', scale: null }} strokeWidth={2} />
    {#if center.image}
      <Image data={[center]} x="x" y="y" width={88} height={88} src={center.image} imageClass="network-plot__portrait" />
    {:else}
      <Text data={[center]} x="x" y="y" text={(d) => d.initials} fontSize={18} fontWeight={600} fill={{ value: () => 'var(--color-text)', scale: null }} />
    {/if}
    <Text data={people} x="x" y="y" text={(d) => d.initials} fontSize={16} fontWeight={600} fill={{ value: () => 'var(--color-text)', scale: null }} />
    <Text data={[center]} x="x" y="y" dy={74} text={(d) => d.name} fontSize={17} fontWeight={600} fill={{ value: () => 'var(--color-text)', scale: null }} />
    <Text data={[center]} x="x" y="y" dy={96} text={(d) => d.note} fontSize={14} fill={{ value: () => 'var(--color-muted)', scale: null }} fontFamily="var(--font-mono)" />
    <Text data={people} x="x" y="y" dy={58} text={(d) => d.name} fontSize={17} fontWeight={600} fill={{ value: () => 'var(--color-text)', scale: null }} />
    <Text data={people} x="x" y="y" dy={80} text={(d) => d.note} fontSize={14} fill={{ value: () => 'var(--color-muted)', scale: null }} fontFamily="var(--font-mono)" />
  </Plot>
</div>

<style>
  .network-plot :global(svg) {
    display: block;
    width: 100%;
    height: auto;
    overflow: visible;
  }
  .network-plot :global(text) {
    font-family: var(--font-sans);
  }
  .network-plot :global(.network-plot__portrait) {
    clip-path: circle(50%);
  }
</style>
