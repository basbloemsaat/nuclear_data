import { describe, expect, it } from 'vitest';
import { parseViewState, presetsFor, serializeViewState } from './url';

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
});
