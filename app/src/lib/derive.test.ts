import { describe, expect, it } from 'vitest';
import { halfLifeSeconds, modeCategory, primaryDecayMode } from './derive';
import type { DecayMode, DecayRecord } from './generated/schema';

const state = { z: 1, a: 1, label: '' };
const mode = (code: string, value?: string, extra: Partial<DecayMode> = {}): DecayMode => ({
	mode: code,
	observed: true,
	intensity: value === undefined ? null : { value, raw: '' },
	raw: '',
	...extra
});

describe('halfLifeSeconds', () => {
	it('converts with the NUBASE year and propagates the uncertainty', () => {
		const d = halfLifeSeconds({
			kind: 'value',
			value: { value: { value: '141', unc: '2', raw: '' }, unit: 'y' },
			raw: ''
		})!;
		expect(d.value).toBeCloseTo(141 * 31_556_926);
		expect(d.unc).toBeCloseTo(2 * 31_556_926);
	});

	it('has no value for stable states or bare limits', () => {
		expect(halfLifeSeconds({ kind: 'stbl', raw: '' })).toBeNull();
		expect(
			halfLifeSeconds({ kind: 'value', limit: { value: { value: '26', relation: '<', raw: '' }, unit: 'ns' }, raw: '' })
		).toBeNull();
	});
});

describe('primaryDecayMode', () => {
	const record = (modes: DecayMode[]): DecayRecord => ({ state, decay_modes: modes });

	it('picks the largest intensity', () => {
		const p = primaryDecayMode(record([mode('B-', '2.9'), mode('EC+B+', '97.1')]))!;
		expect(p.mode.mode).toBe('EC+B+');
		expect(p.basis).toBe('largest-intensity');
	});

	it('ignores upper limits when ranking', () => {
		const p = primaryDecayMode(record([mode('SF', '50', { intensity: { value: '50', relation: '<', raw: '' } }), mode('A', '10')]))!;
		expect(p.mode.mode).toBe('A');
	});

	it('falls back to the first listed mode and marks unobserved modes as estimates', () => {
		const p = primaryDecayMode(record([mode('B-', undefined, { observed: false }), mode('B-n', undefined, { observed: false })]))!;
		expect(p.mode.mode).toBe('B-');
		expect(p.basis).toBe('first-listed');
		expect(p.estimate).toBe(true);
	});

	it('has none for a stable state with an unobserved allowed mode', () => {
		const stable: DecayRecord = { state, half_life: { kind: 'stbl', raw: '' }, decay_modes: [mode('A', undefined, { observed: false })] };
		expect(primaryDecayMode(stable)).toBeNull();
	});

	it('has none without decay modes', () => {
		expect(primaryDecayMode(record([]))).toBeNull();
	});
});

describe('modeCategory', () => {
	it.each([
		['B-n', 'beta-minus'], ['2B-', 'beta-minus'], ['B+p', 'beta-plus'], ['EC', 'beta-plus'], ['e+', 'beta-plus'],
		['A', 'alpha'], ['IT', 'it'], ['SF', 'sf'], ['2p', 'proton'], ['n', 'neutron'], ['14C', 'other']
	])('%s -> %s', (code, expected) => {
		expect(modeCategory(code)).toBe(expected);
	});
});
