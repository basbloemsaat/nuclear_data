import { describe, expect, it } from 'vitest';
import { parseQuery } from './search';
import type { Element } from './generated/schema';

const elements: Element[] = [
	{ z: 0, symbol: 'n', names: { en: 'Neutron' } },
	{ z: 1, symbol: 'H', names: { en: 'Hydrogen' } },
	{ z: 7, symbol: 'N', names: { en: 'Nitrogen' } },
	{ z: 15, symbol: 'P', names: { en: 'Phosphorus' } },
	{ z: 93, symbol: 'Np', names: { en: 'Neptunium' } },
	{ z: 95, symbol: 'Am', names: { en: 'Americium' } },
	{ z: 82, symbol: 'Pb', names: { en: 'Lead' } }
];

describe('parseQuery', () => {
	it.each([
		['Am-242m', { z: 95, a: 242, label: 'm' }],
		['am242m', { z: 95, a: 242, label: 'm' }],
		['242mAm', { z: 95, a: 242, label: 'm' }],
		['242Am', { z: 95, a: 242, label: '' }],
		['242 Am', { z: 95, a: 242, label: '' }],
		['americium 242', { z: 95, a: 242, label: '' }],
		['Americium-242m', { z: 95, a: 242, label: 'm' }],
		['14N', { z: 7, a: 14, label: '' }],
		['238Np', { z: 93, a: 238, label: '' }],
		['31P', { z: 15, a: 31, label: '' }],
		['n-14', { z: 7, a: 14, label: '' }],
		['n-1', { z: 0, a: 1, label: '' }],
		['1n', { z: 0, a: 1, label: '' }],
		['Z=95', { z: 95 }],
		['z=95 n=147', { z: 95, n: 147 }],
		['A=208', { a: 208 }],
		['lead', { z: 82 }]
	])('%s', (q, expected) => {
		expect(parseQuery(q, elements, 'en')).toEqual(expected);
	});

	it('returns null for nonsense', () => {
		expect(parseQuery('xyzzy', elements, 'en')).toBeNull();
	});
});
