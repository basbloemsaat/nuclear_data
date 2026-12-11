<script lang="ts">
	// The Segrè chart on Canvas (ADR 0004): N horizontally, Z vertically.
	import type { Nuclide } from '../data/types';
	import { strings } from '../strings';
	import type { Colouring, Viewport } from '../url';
	import { cellStyle, textColour } from './colourings';
	import { cellLines, detailLevel, isomerCount } from './detail';

	interface Props {
		nuclides: Nuclide[];
		colouring: Colouring;
		selected: { z: number; a: number } | null;
		viewport: Viewport | null;
		onviewport: (v: Viewport) => void;
		onselect: (n: Nuclide) => void;
	}

	let { nuclides, colouring, selected, viewport, onviewport, onselect }: Props = $props();

	const MIN_CELL = 3;
	const MAX_CELL = 260;

	let canvas: HTMLCanvasElement;
	let width = $state(0);
	let height = $state(0);

	const byPosition = $derived(new Map(nuclides.map((n) => [`${n.n},${n.z}`, n])));
	const bounds = $derived.by(() => {
		let maxN = 0;
		let maxZ = 0;
		for (const n of nuclides) {
			maxN = Math.max(maxN, n.n);
			maxZ = Math.max(maxZ, n.z);
		}
		return { maxN, maxZ };
	});

	/** The whole chart, fitted to the canvas. */
	function fitted(): Viewport {
		const cell = Math.max(MIN_CELL, Math.min((width - 16) / (bounds.maxN + 1), (height - 16) / (bounds.maxZ + 1)));
		return { n: bounds.maxN / 2, z: bounds.maxZ / 2, cell };
	}

	const view = $derived(viewport ?? (width > 0 ? fitted() : null));

	function toScreen(v: Viewport, n: number, z: number): [number, number] {
		return [(n - v.n) * v.cell + width / 2, height / 2 - (z - v.z) * v.cell];
	}

	function toChart(v: Viewport, x: number, y: number): [number, number] {
		return [v.n + (x - width / 2) / v.cell, v.z - (y - height / 2) / v.cell];
	}

	let hatch: CanvasPattern | null = null;
	function hatchPattern(ctx: CanvasRenderingContext2D, dpr: number): CanvasPattern | null {
		if (hatch) return hatch;
		const size = Math.round(7 * dpr);
		const c = document.createElement('canvas');
		c.width = c.height = size;
		const g = c.getContext('2d')!;
		g.strokeStyle = 'rgba(0,0,0,0.55)';
		g.lineWidth = Math.max(1, dpr);
		g.beginPath();
		for (const o of [-size, 0, size]) {
			g.moveTo(o, size);
			g.lineTo(o + size, 0);
		}
		g.stroke();
		hatch = ctx.createPattern(c, 'repeat');
		return hatch;
	}

	function draw() {
		if (!canvas || !view) return;
		const dpr = window.devicePixelRatio || 1;
		if (canvas.width !== Math.round(width * dpr) || canvas.height !== Math.round(height * dpr)) {
			canvas.width = Math.round(width * dpr);
			canvas.height = Math.round(height * dpr);
			hatch = null;
		}
		const ctx = canvas.getContext('2d')!;
		ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
		ctx.clearRect(0, 0, width, height);

		const v = view;
		const level = detailLevel(v.cell);
		const gap = v.cell >= 8 ? 1 : 0;
		const [n0, z1] = toChart(v, 0, 0);
		const [n1, z0] = toChart(v, width, height);
		const pattern = hatchPattern(ctx, dpr);

		for (const nuc of nuclides) {
			if (nuc.n < n0 - 1 || nuc.n > n1 + 1 || nuc.z < z0 - 1 || nuc.z > z1 + 1) continue;
			const [cx, cy] = toScreen(v, nuc.n, nuc.z);
			const x = cx - v.cell / 2 + gap / 2;
			const y = cy - v.cell / 2 + gap / 2;
			const s = v.cell - gap;
			const style = cellStyle(nuc, colouring);
			ctx.fillStyle = style.fill;
			ctx.fillRect(x, y, s, s);
			if (style.fill === '#FFFFFF' && v.cell >= 6) {
				ctx.strokeStyle = '#999';
				ctx.lineWidth = 1;
				ctx.strokeRect(x + 0.5, y + 0.5, s - 1, s - 1);
			}
			if (style.hatched && pattern) {
				ctx.fillStyle = pattern;
				ctx.fillRect(x, y, s, s);
			}
			const fg = textColour(style.fill);

			// Isomer marker: a corner triangle, with the count once there is room.
			const isomers = isomerCount(nuc);
			if (isomers > 0 && v.cell >= 8) {
				const t = Math.min(14, s * 0.28);
				ctx.fillStyle = fg;
				ctx.beginPath();
				ctx.moveTo(x + s - t, y);
				ctx.lineTo(x + s, y);
				ctx.lineTo(x + s, y + t);
				ctx.closePath();
				ctx.fill();
				if (level !== 'overview' && level !== 'symbol' && isomers > 1) {
					ctx.font = `${Math.max(8, t * 0.6)}px system-ui, sans-serif`;
					ctx.textAlign = 'right';
					ctx.textBaseline = 'top';
					ctx.fillText(String(isomers), x + s - t - 1, y + 1);
				}
			}

			const lines = cellLines(nuc, level);
			if (lines.length) {
				const pad = Math.max(2, s * 0.06);
				const fontSize = level === 'symbol' ? Math.min(14, s * 0.32) : Math.min(13, Math.max(9, s * 0.13));
				const lineHeight = fontSize * 1.2;
				const fits = lines.filter((l, i) => {
					ctx.font = `${l.strong ? '600 ' : ''}${l.strong ? fontSize * 1.15 : fontSize}px system-ui, sans-serif`;
					return i === 0 || ctx.measureText(l.text).width <= s - 2 * pad;
				});
				const maxLines = Math.floor((s - 2 * pad) / lineHeight);
				const shown = fits.slice(0, maxLines);
				ctx.fillStyle = fg;
				ctx.textAlign = 'center';
				ctx.textBaseline = 'middle';
				const top = cy - ((shown.length - 1) * lineHeight) / 2;
				shown.forEach((l, i) => {
					ctx.font = `${l.strong ? '600 ' : ''}${l.strong ? fontSize * 1.15 : fontSize}px system-ui, sans-serif`;
					ctx.fillText(l.text, cx, top + i * lineHeight, s - 2 * pad);
				});
			}
		}

		if (selected) {
			const [cx, cy] = toScreen(v, selected.a - selected.z, selected.z);
			ctx.strokeStyle = '#ff2d2d';
			ctx.lineWidth = Math.max(2, Math.min(4, v.cell * 0.08));
			ctx.strokeRect(cx - v.cell / 2, cy - v.cell / 2, v.cell, v.cell);
		}
	}

	let frame = 0;
	$effect(() => {
		// Redraw whenever anything the drawing depends on changes.
		void [view, colouring, selected, nuclides, width, height];
		cancelAnimationFrame(frame);
		frame = requestAnimationFrame(draw);
		return () => cancelAnimationFrame(frame);
	});

	// --- Interaction -----------------------------------------------------------

	function setView(next: Viewport) {
		const cell = Math.min(MAX_CELL, Math.max(MIN_CELL, next.cell));
		onviewport({
			n: Math.min(bounds.maxN + 5, Math.max(-5, next.n)),
			z: Math.min(bounds.maxZ + 5, Math.max(-5, next.z)),
			cell
		});
	}

	function zoomAt(x: number, y: number, factor: number) {
		if (!view) return;
		const [n, z] = toChart(view, x, y);
		const cell = Math.min(MAX_CELL, Math.max(MIN_CELL, view.cell * factor));
		// Keep the chart point under (x, y) fixed.
		setView({ n: n - (x - width / 2) / cell, z: z + (y - height / 2) / cell, cell });
	}

	const pointers = new Map<number, { x: number; y: number }>();
	let dragDistance = 0;
	let pinchDistance = 0;

	function local(e: PointerEvent | WheelEvent | MouseEvent): [number, number] {
		const r = canvas.getBoundingClientRect();
		return [e.clientX - r.left, e.clientY - r.top];
	}

	function onpointerdown(e: PointerEvent) {
		canvas.setPointerCapture(e.pointerId);
		const [x, y] = local(e);
		pointers.set(e.pointerId, { x, y });
		if (pointers.size === 1) dragDistance = 0;
		if (pointers.size === 2) {
			const [a, b] = [...pointers.values()];
			pinchDistance = Math.hypot(a.x - b.x, a.y - b.y);
		}
	}

	function onpointermove(e: PointerEvent) {
		const prev = pointers.get(e.pointerId);
		if (!prev || !view) return;
		const [x, y] = local(e);
		pointers.set(e.pointerId, { x, y });
		if (pointers.size === 1) {
			dragDistance += Math.hypot(x - prev.x, y - prev.y);
			setView({ ...view, n: view.n - (x - prev.x) / view.cell, z: view.z + (y - prev.y) / view.cell });
		} else if (pointers.size === 2) {
			dragDistance = Infinity;
			const [a, b] = [...pointers.values()];
			const d = Math.hypot(a.x - b.x, a.y - b.y);
			if (pinchDistance > 0) zoomAt((a.x + b.x) / 2, (a.y + b.y) / 2, d / pinchDistance);
			pinchDistance = d;
		}
	}

	function onpointerup(e: PointerEvent) {
		const wasTap = pointers.size === 1 && dragDistance < 5;
		pointers.delete(e.pointerId);
		if (wasTap && view) {
			const [x, y] = local(e);
			const [n, z] = toChart(view, x, y);
			const hit = byPosition.get(`${Math.round(n)},${Math.round(z)}`);
			if (hit) onselect(hit);
		}
	}

	function onwheel(e: WheelEvent) {
		e.preventDefault();
		const [x, y] = local(e);
		const delta = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY;
		zoomAt(x, y, Math.exp(-delta * 0.0015));
	}

	function onkeydown(e: KeyboardEvent) {
		if (!view) return;
		const step = Math.max(1, 60 / view.cell);
		const moves: Record<string, [number, number]> = {
			ArrowLeft: [-step, 0],
			ArrowRight: [step, 0],
			ArrowUp: [0, step],
			ArrowDown: [0, -step]
		};
		if (moves[e.key]) {
			setView({ ...view, n: view.n + moves[e.key][0], z: view.z + moves[e.key][1] });
		} else if (e.key === '+' || e.key === '=') zoomAt(width / 2, height / 2, 1.25);
		else if (e.key === '-' || e.key === '_') zoomAt(width / 2, height / 2, 0.8);
		else if (e.key === '0') onviewport(fitted());
		else return;
		e.preventDefault();
	}

	// Wheel listeners must be non-passive to prevent page zoom/scroll.
	$effect(() => {
		canvas.addEventListener('wheel', onwheel, { passive: false });
		return () => canvas.removeEventListener('wheel', onwheel);
	});
</script>

<!-- The chart is a pan/zoom widget operated by keyboard and pointer; role="application" passes keys through to it. -->
<!-- svelte-ignore a11y_no_noninteractive_element_interactions, a11y_no_noninteractive_tabindex -->
<div
	class="chart"
	bind:clientWidth={width}
	bind:clientHeight={height}
	role="application"
	tabindex="0"
	aria-label={strings.chart.label}
	{onkeydown}
>
	<canvas
		bind:this={canvas}
		style:width="{width}px"
		style:height="{height}px"
		{onpointerdown}
		{onpointermove}
		{onpointerup}
		onpointercancel={(e) => pointers.delete(e.pointerId)}
	></canvas>
</div>

<style>
	.chart {
		position: absolute;
		inset: 0;
		overflow: hidden;
	}
	.chart:focus-visible {
		outline: 2px solid var(--link);
		outline-offset: -2px;
	}
	canvas {
		display: block;
		touch-action: none;
		cursor: grab;
	}
	canvas:active {
		cursor: grabbing;
	}
</style>
