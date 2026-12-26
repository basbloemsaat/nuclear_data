<script lang="ts">
	// A still of the whole Segrè chart for the front page. Same cell styles as the
	// interactive chart, but no interaction, so it doesn't capture scrolling.
	import type { Nuclide } from '../data/types';
	import { strings } from '../strings';
	import { cellStyle } from './colourings';
	import { createHatch } from './hatch';

	let { nuclides }: { nuclides: Nuclide[] } = $props();

	const TICKS_N = [0, 50, 100, 150];
	const TICKS_Z = [0, 50, 100];
	const MARGIN = { left: 44, right: 6, top: 6, bottom: 40 };

	let canvas: HTMLCanvasElement;
	let width = $state(0);
	let height = $state(0);

	$effect(() => {
		if (nuclides.length === 0 || width === 0) return;
		const dpr = window.devicePixelRatio || 1;
		canvas.width = Math.round(width * dpr);
		canvas.height = Math.round(height * dpr);
		const ctx = canvas.getContext('2d')!;
		const { color, fontFamily } = getComputedStyle(canvas);

		const columns = Math.max(...nuclides.map((n) => n.n)) + 1;
		const rows = Math.max(...nuclides.map((n) => n.z)) + 1;
		const cell = Math.min(
			((width - MARGIN.left - MARGIN.right) * dpr) / columns,
			((height - MARGIN.top - MARGIN.bottom) * dpr) / rows
		);
		const gap = cell >= 5 ? 1 : 0;
		const plotWidth = Math.round(cell * columns);
		const plotHeight = Math.round(cell * rows);
		const left = Math.round(MARGIN.left * dpr + ((width - MARGIN.left - MARGIN.right) * dpr - plotWidth) / 2);
		const bottom = Math.round(MARGIN.top * dpr) + plotHeight;

		const hatch = createHatch(ctx, dpr);
		for (const nuc of nuclides) {
			// Edges on whole device pixels, so neighbouring cells meet without seams.
			const x = left + Math.round(nuc.n * cell);
			const y = bottom - Math.round((nuc.z + 1) * cell);
			const w = left + Math.round((nuc.n + 1) * cell) - x - gap;
			const h = bottom - Math.round(nuc.z * cell) - y - gap;
			const style = cellStyle(nuc, 'decay');
			ctx.fillStyle = style.fill;
			ctx.fillRect(x, y, w, h);
			if (style.hatched && hatch) {
				ctx.fillStyle = hatch;
				ctx.fillRect(x, y, w, h);
			}
		}

		// Axes
		const line = Math.max(1, Math.round(dpr));
		const offset = Math.round(4 * dpr);
		const tick = Math.round(4 * dpr);
		ctx.fillStyle = color;
		ctx.fillRect(left, bottom + offset, plotWidth, line);
		ctx.fillRect(left - offset - line, bottom - plotHeight, line, plotHeight);
		ctx.font = `${12 * dpr}px ${fontFamily}`;
		ctx.textAlign = 'center';
		ctx.textBaseline = 'top';
		for (const n of TICKS_N) {
			const x = left + Math.round((n + 0.5) * cell);
			ctx.fillRect(x, bottom + offset, line, tick);
			ctx.fillText(String(n), x, bottom + offset + tick + 2 * dpr);
		}
		ctx.fillText(strings.home.neutrons, left + plotWidth / 2, bottom + offset + tick + 17 * dpr);
		ctx.textAlign = 'right';
		ctx.textBaseline = 'middle';
		for (const z of TICKS_Z) {
			const y = bottom - Math.round((z + 0.5) * cell);
			ctx.fillRect(left - offset - tick, y, tick, line);
			ctx.fillText(String(z), left - offset - tick - 3 * dpr, y);
		}
		ctx.save();
		ctx.translate(left - offset - tick - 27 * dpr, bottom - plotHeight / 2);
		ctx.rotate(-Math.PI / 2);
		ctx.textAlign = 'center';
		ctx.fillText(strings.home.protons, 0, 0);
		ctx.restore();
	});
</script>

<div class="figure" bind:clientWidth={width} bind:clientHeight={height} role="img" aria-label={strings.home.figureAlt}>
	<canvas bind:this={canvas}></canvas>
</div>

<style>
	.figure {
		/* The plot's own shape plus its margins. */
		aspect-ratio: 1.45;
		position: relative;
	}
	canvas {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
	}
</style>
