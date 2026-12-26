// The URL fully describes the view (ADR 0006): active sources, cell colouring,
// selected nuclear state and chart viewport. Open panels are left out.
import type { ActiveSources, Family, SourceInfo, StateKey } from './data/types';
import { FAMILIES } from './data/types';

export const COLOURINGS = ['decay', 'halflife'] as const;
export type Colouring = (typeof COLOURINGS)[number];

export interface Viewport {
	n: number; // chart centre
	z: number;
	cell: number; // cell size in CSS pixels
}

export interface ViewState {
	sources: ActiveSources;
	colouring: Colouring;
	selected: StateKey | null;
	viewport: Viewport | null;
}

export interface Preset {
	id: string;
	sources: ActiveSources;
}

export function presetsFor(sourceIds: string[]): Preset[] {
	// One preset per source that covers every family; more are added as sources arrive.
	return sourceIds.map((id) => ({ id, sources: Object.fromEntries(FAMILIES.map((f) => [f, id])) as ActiveSources }));
}

/** Used when a link names no source. Links always store the source, so changing this keeps them working (ADR 0006). */
export const DEFAULT_SOURCE = 'nubase2026';

/** Presets for the sources that cover every family. The first one is the default. */
export function availablePresets(available: SourceInfo[]): Preset[] {
	const ids = available.filter((s) => FAMILIES.every((f) => s.families.includes(f))).map((s) => s.id);
	return presetsFor([...ids.filter((id) => id === DEFAULT_SOURCE), ...ids.filter((id) => id !== DEFAULT_SOURCE)]);
}

/**
 * Whether a query string describes a chart view. The chart used to live at the site
 * root, so shared links to it still arrive there and are sent on (ADR 0006).
 */
export function hasViewState(params: Pick<URLSearchParams, 'has'>): boolean {
	return ['src', 'c', 's', 'v'].some((p) => params.has(p));
}

export function matchingPreset(sources: ActiveSources, presets: Preset[]): Preset | undefined {
	return presets.find((p) => FAMILIES.every((f) => p.sources[f] === sources[f]));
}

const STATE = /^(\d+)-(\d+)-([a-z]?)$/;

export function parseViewState(params: Pick<URLSearchParams, 'get'>, presets: Preset[], defaultPreset: Preset): ViewState {
	const preset = presets.find((p) => p.id === params.get('src')) ?? defaultPreset;
	const sources = { ...preset.sources };
	for (const f of FAMILIES) {
		const override = params.get(`src.${f}`);
		if (override) sources[f] = override;
	}
	const c = params.get('c');
	const colouring = (COLOURINGS as readonly string[]).includes(c ?? '') ? (c as Colouring) : 'decay';
	const s = params.get('s');
	const selected = s && STATE.test(s) ? (s as StateKey) : null;
	let viewport: Viewport | null = null;
	const v = params.get('v')?.split(',').map(Number);
	if (v && v.length === 3 && v.every(Number.isFinite) && v[2] > 0) viewport = { n: v[0], z: v[1], cell: v[2] };
	return { sources, colouring, selected, viewport };
}

/** Writes a preset when the sources match one, and per-family overrides otherwise. */
export function serializeViewState(state: ViewState, presets: Preset[]): URLSearchParams {
	const params = new URLSearchParams();
	const preset = matchingPreset(state.sources, presets);
	if (preset) params.set('src', preset.id);
	else {
		params.set('src', presets[0].id);
		for (const f of FAMILIES as readonly Family[])
			if (state.sources[f] !== presets[0].sources[f]) params.set(`src.${f}`, state.sources[f]);
	}
	params.set('c', state.colouring);
	if (state.selected) params.set('s', state.selected);
	if (state.viewport) {
		const { n, z, cell } = state.viewport;
		params.set('v', `${n.toFixed(1)},${z.toFixed(1)},${cell.toFixed(1)}`);
	}
	return params;
}
