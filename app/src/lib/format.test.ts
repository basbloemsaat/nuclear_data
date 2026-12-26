import { describe, expect, it } from 'vitest';
import { formatBare, formatMode, formatSpinParity, formatValue, lastDigitUnits } from './format';
import type { SpinParity, Value } from './generated/schema';

const v = (x: Partial<Value>): Value => ({ raw: '', ...x });

describe('formatValue', () => {
	it.each([
		[v({ value: '609.8', unc: '0.6' }), '609.8(6)'],
		[v({ value: '1.27', unc: '0.30' }), '1.27(30)'],
		[v({ value: '83.4', unc: '13.2' }), '83.4(132)'],
		[v({ value: '-5951.6', unc: '0.5' }), '−5951.6(5)'],
		[v({ value: '1.28e-7', unc: '2.5E-8' }), '1.28(25)×10⁻⁷'],
		[v({ value: '6.3E-4', relation: '<' }), '<6.3×10⁻⁴'],
		[v({ value: '12', unc: '5', estimate: true }), '12#(5#)'],
		[v({ value: '0.13', unc_plus: '0.18', unc_minus: '0.08' }), '0.13(+18−8)'],
		[v({ value: '0.1', relation: '~' }), '≈0.1'],
		[v({ relation: '?' }), '?']
	])('%o -> %s', (value, expected) => {
		expect(formatValue(value)).toBe(expected);
	});

	it('falls back to the absolute uncertainty when it is finer than the value', () => {
		expect(lastDigitUnits('12', '0.5')).toBeNull();
		expect(formatValue(v({ value: '12', unc: '0.5' }))).toBe('12(0.5)');
	});

	it('never rounds the bare value', () => {
		expect(formatBare(v({ value: '3.783', unc: '0.012' }))).toBe('3.783');
		expect(formatBare(v({ value: '10', estimate: true }))).toBe('10#');
	});
});

describe('formatSpinParity', () => {
	const sp = (x: Partial<SpinParity>): SpinParity => ({ raw: '', ...x });
	it.each([
		[sp({ options: [{ spin: '3/2', parity: '-' }], measured: true }), '3/2−*'],
		[sp({ options: [{ spin: '1', spin_tentative: true, parity: '+' }, { spin: '2', spin_tentative: true, parity: '+' }] }), '(1,2)+'],
		[sp({ options: [{ spin: '3', spin_tentative: true, parity: '-', parity_tentative: true }, { spin: '4', spin_tentative: true, parity: '-', parity_tentative: true }], estimate: true }), '(3−,4−)#'],
		[sp({ options: [{ spin: '1', parity: '-', estimate: true }, { spin: '2', parity: '-', estimate: true }], estimate: true }), '1−#,2−#'],
		[sp({ options: [{ spin: '1/2', spin_tentative: true, parity: '+' }, { spin: '9/2', spin_tentative: true, parity: '+' }], range: true }), '(1/2:9/2)+'],
		[sp({ options: [{ spin: '3/2', spin_tentative: true, parity: '+', parity_tentative: true, parity_estimate: true }] }), '(3/2)(+#)']
	])('%#', (value, expected) => {
		expect(formatSpinParity(value)).toBe(expected);
	});
});

describe('formatMode', () => {
	it.each([
		['B-', 'β⁻'], ['B+p', 'β⁺p'], ['B-2n', 'β⁻2n'], ['B+A', 'β⁺α'], ['2B-', '2β⁻'],
		['A', 'α'], ['EC+B+', 'EC+β⁺'], ['B', 'β'], ['24Ne+26Ne', '²⁴Ne+²⁶Ne'], ['14C', '¹⁴C'],
		['B+3Ap', 'β⁺3αp'], ['2G', '2γ']
	])('%s -> %s', (code, expected) => {
		expect(formatMode(code)).toBe(expected);
	});
});
