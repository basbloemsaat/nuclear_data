// Cell colourings (GLOSSARY). Colour-blind safe palettes: Okabe–Ito for categories,
// viridis for half-life. Estimates are hatched and missing values grey (round 3, Q3).
import { halfLifeSeconds, primaryDecayMode, type ModeCategory } from '../derive';
import type { Nuclide } from '../data/types';
import { strings } from '../strings';
import type { Colouring } from '../url';

export interface CellStyle {
	fill: string;
	hatched: boolean;
}

export const NO_DATA = '#b8b8b8';
const STABLE = '#000000';

const CATEGORY_COLOURS: Record<ModeCategory, string> = {
	'beta-minus': '#56B4E9',
	'beta-plus': '#CC79A7',
	alpha: '#F0E442',
	it: '#FFFFFF',
	sf: '#009E73',
	proton: '#E69F00',
	neutron: '#0072B2',
	other: '#D55E00'
};

// Viridis, sampled at 9 points.
const VIRIDIS = ['#440154', '#472d7b', '#3b528b', '#2c728e', '#21918c', '#28ae80', '#5ec962', '#addc30', '#fde725'];
export const HALF_LIFE_RANGE: [number, number] = [-12, 18]; // log10 seconds: 1 ps … 30 Gy
export const HALF_LIFE_TICKS: [number, string][] = [
	[-12, '1 ps'], [-9, '1 ns'], [-6, '1 µs'], [-3, '1 ms'], [0, '1 s'],
	[Math.log10(3600), '1 h'], [Math.log10(31_556_926), '1 y'], [Math.log10(31_556_926e3), '1 ky'],
	[Math.log10(31_556_926e6), '1 My'], [Math.log10(31_556_926e9), '1 Gy']
]; // prettier-ignore

function hexToRgb(h: string): [number, number, number] {
	const n = parseInt(h.slice(1), 16);
	return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

export function viridis(t: number): string {
	const x = Math.min(1, Math.max(0, t)) * (VIRIDIS.length - 1);
	const i = Math.min(VIRIDIS.length - 2, Math.floor(x));
	const [a, b] = [hexToRgb(VIRIDIS[i]), hexToRgb(VIRIDIS[i + 1])];
	const f = x - i;
	const c = a.map((v, k) => Math.round(v + (b[k] - v) * f));
	return `rgb(${c[0]},${c[1]},${c[2]})`;
}

export function halfLifeColour(seconds: number): string {
	const [lo, hi] = HALF_LIFE_RANGE;
	return viridis((Math.log10(seconds) - lo) / (hi - lo));
}

/** Cells are coloured by the ground state (round 4, Q3). */
export function cellStyle(nuclide: Nuclide, colouring: Colouring): CellStyle {
	const ground = nuclide.states.find((s) => s.ref.label === '');
	const h = ground?.decay?.half_life;
	if (h?.kind === 'stbl') return { fill: STABLE, hatched: false };
	if (colouring === 'decay') {
		const p = primaryDecayMode(ground?.decay);
		if (!p) return { fill: NO_DATA, hatched: false };
		return { fill: CATEGORY_COLOURS[p.category], hatched: p.estimate };
	}
	if (h?.kind === 'p-unst') return { fill: viridis(0), hatched: false };
	const s = halfLifeSeconds(h);
	if (!s) return { fill: NO_DATA, hatched: false };
	return { fill: halfLifeColour(s.value), hatched: s.estimate };
}

export interface LegendEntry {
	label: string;
	fill: string;
	hatched?: boolean;
}

export function legendEntries(colouring: Colouring): LegendEntry[] {
	const common: LegendEntry[] = [
		{ label: strings.noData, fill: NO_DATA },
		{ label: strings.hatched, fill: '#ffffff', hatched: true }
	];
	if (colouring === 'decay')
		return [
			{ label: strings.stable, fill: STABLE },
			...(Object.keys(CATEGORY_COLOURS) as ModeCategory[]).map((c) => ({
				label: strings.categories[c],
				fill: CATEGORY_COLOURS[c]
			})),
			...common
		];
	return [
		{ label: strings.stable, fill: STABLE },
		{ label: strings.particleUnstable, fill: viridis(0) },
		...common
	];
}

/** Black or white text, whichever reads better on `fill`. */
export function textColour(fill: string): string {
	let rgb: number[];
	if (fill.startsWith('#')) rgb = hexToRgb(fill);
	else rgb = fill.match(/\d+/g)!.map(Number);
	const lum = (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255;
	return lum > 0.5 ? '#000000' : '#ffffff';
}
