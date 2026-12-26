import { describe, expect, it } from 'vitest';
import { FAMILIES, type SourceInfo } from './data/types';
import { availablePresets, hasViewState, parseViewState, presetsFor, serializeViewState } from './url';

const presets = presetsFor(['nubase2020', 'nubase2016']);

describe('view state in the URL', () => {
	it('round-trips', () => {
		const state = parseViewState(new URLSearchParams('src=nubase2020&c=halflife&s=95-242-m&v=147.0,95.0,40.0'), presets, presets[0]);
		expect(state.colouring).toBe('halflife');
		expect(state.selected).toBe('95-242-m');
		expect(state.viewport).toEqual({ n: 147, z: 95, cell: 40 });
		expect(serializeViewState(state, presets).toString()).toBe('src=nubase2020&c=halflife&s=95-242-m&v=147.0%2C95.0%2C40.0');
	});

	it('keeps per-family overrides', () => {
		const state = parseViewState(new URLSearchParams('src=nubase2020&src.masses=nubase2016'), presets, presets[0]);
		expect(state.sources.masses).toBe('nubase2016');
		expect(state.sources.decay).toBe('nubase2020');
		expect(serializeViewState(state, presets).get('src.masses')).toBe('nubase2016');
	});

	it('falls back to defaults on bad input', () => {
		const state = parseViewState(new URLSearchParams('c=bogus&s=242Am&v=1,2'), presets, presets[0]);
		expect(state).toEqual({ sources: presets[0].sources, colouring: 'decay', selected: null, viewport: null });
	});

	it('defaults to NUBASE2026 but keeps the source a link names', () => {
		const source = (id: string) => ({ id, families: [...FAMILIES] }) as unknown as SourceInfo;
		const available = availablePresets([source('nubase2020'), source('nubase2026')]);
		const open = (query: string) => parseViewState(new URLSearchParams(query), available, available[0]).sources;
		expect(open('')).toEqual(available.find((p) => p.id === 'nubase2026')!.sources);
		expect(open('src=nubase2020').decay).toBe('nubase2020');
		expect(open('src=nubase2020&src.masses=nubase2026')).toMatchObject({ masses: 'nubase2026', decay: 'nubase2020' });
	});

	it('recognises links to the chart from when it was at the site root', () => {
		expect(hasViewState(new URLSearchParams('src=nubase2020&c=decay'))).toBe(true);
		expect(hasViewState(new URLSearchParams('s=95-242-m'))).toBe(true);
		expect(hasViewState(new URLSearchParams(''))).toBe(false);
		expect(hasViewState(new URLSearchParams('utm_source=x'))).toBe(false);
	});
});
