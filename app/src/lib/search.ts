// Search queries: Am-242m, Am242m, 242mAm, 242Am, americium 242, americium-242m, Z=95, Z=95 N=147, A=208.
import type { Element } from './generated/schema';
import type { Lang } from './strings';

export interface SearchQuery {
	z?: number;
	n?: number;
	a?: number;
	label?: string;
}

const LABEL = '([mnpqrxij]?)';

/** Exact-case symbol first (n is the neutron, N nitrogen), then any case, then names. */
function elementsBy(text: string, elements: Element[], lang: Lang): Element[] {
	const t = text.toLowerCase();
	const name = (e: Element, l: string) => (e.names[l] ?? '').toLowerCase() === t;
	return [
		...elements.filter((e) => e.symbol === text),
		...elements.filter((e) => e.symbol !== text && e.symbol.toLowerCase() === t),
		...elements.filter((e) => name(e, lang) || name(e, 'en'))
	];
}

/** The first candidate that can have mass number `a` (the neutron only has A = 1). */
function elementBy(text: string, elements: Element[], lang: Lang, a?: number): Element | undefined {
	return elementsBy(text, elements, lang).find((e) => a === undefined || (e.z === 0 ? a === 1 : a > e.z));
}

export function parseQuery(raw: string, elements: Element[], lang: Lang): SearchQuery | null {
	const q = raw.trim().replace(/\s+/g, ' ');
	if (!q) return null;

	const numeric = /^(?:([ZNA])\s*=\s*(\d+)[ ,]*)+$/i;
	if (numeric.test(q)) {
		const out: SearchQuery = {};
		for (const m of q.matchAll(/([ZNA])\s*=\s*(\d+)/gi)) out[m[1].toLowerCase() as 'z' | 'n' | 'a'] = Number(m[2]);
		return out;
	}

	// element then mass number: Am-242m, Am242m, americium 242, americium-242m
	let m = new RegExp(`^([a-z]+)[ -]?(\\d+)${LABEL}$`, 'i').exec(q);
	if (m) {
		const e = elementBy(m[1], elements, lang, Number(m[2]));
		if (e) return { z: e.z, a: Number(m[2]), label: m[3].toLowerCase() };
	}
	// mass number then element: 242mAm, 242Am, 242 Am, 242m Am
	m = /^(\d+) ?([a-z]+)$/i.exec(q);
	if (m) {
		// Try all letters as the element first, so 238Np is neptunium, not isomer "N" of P.
		const whole = elementBy(m[2], elements, lang, Number(m[1]));
		if (whole) return { z: whole.z, a: Number(m[1]), label: '' };
		const label = new RegExp(`^${LABEL} ?([a-z]+)$`, 'i').exec(m[2]);
		const e = label?.[1] && elementBy(label[2], elements, lang, Number(m[1]));
		if (e) return { z: e.z, a: Number(m[1]), label: label[1].toLowerCase() };
	}
	// element only: americium, Am
	const e = elementBy(q, elements, lang);
	if (e) return { z: e.z };
	return null;
}
