// Detail levels (GLOSSARY): fixed amounts of information per cell, chosen by zoom.
// A value that does not fit is left out, never rounded (round 4, Q2).
import { primaryDecayMode } from '../derive';
import { formatBare, formatMode, formatSpinParity, formatUnit } from '../format';
import type { NuclearState, Nuclide } from '../data/types';
import { strings } from '../strings';

export type DetailLevel = 'overview' | 'symbol' | 'summary' | 'full';

export function detailLevel(cell: number): DetailLevel {
	if (cell < 18) return 'overview';
	if (cell < 44) return 'symbol';
	if (cell < 96) return 'summary';
	return 'full';
}

export function halfLifeText(s: NuclearState | undefined): string | null {
	const h = s?.decay?.half_life;
	if (!h) return null;
	if (h.kind !== 'value') return strings.panel[h.kind];
	const q = h.value ?? h.limit;
	return q ? `${formatBare(q.value)} ${formatUnit(q.unit)}` : null;
}

/** Lines of text for a cell, most important first. Each line is dropped if it doesn't fit. */
export function cellLines(n: Nuclide, level: DetailLevel): { text: string; strong?: boolean }[] {
	if (level === 'overview') return [];
	const lines: { text: string; strong?: boolean }[] = [{ text: `${n.a}${n.element.symbol}`, strong: true }];
	if (level === 'symbol') return lines;

	const ground = n.states.find((s) => s.ref.label === '');
	const hl = halfLifeText(ground);
	if (hl) lines.push({ text: hl });
	if (ground?.abundance) lines.push({ text: `${formatBare(ground.abundance.isotopic_abundance)}%` });
	else {
		const p = primaryDecayMode(ground?.decay);
		if (p) lines.push({ text: formatMode(p.mode.mode) });
	}
	if (level === 'summary') return lines;

	const me = ground?.masses?.mass_excess_kev;
	if (me) lines.push({ text: `Δ ${formatBare(me)} keV` });
	const sp = ground?.spinParity?.spin_parity;
	if (sp) lines.push({ text: formatSpinParity(sp) });
	for (const s of n.states) {
		if (s.record?.kind !== 'isomer') continue;
		const t = halfLifeText(s);
		lines.push({ text: `${s.ref.label}: ${t ?? strings.panel.missing}` });
	}
	return lines;
}

export function isomerCount(n: Nuclide): number {
	return n.states.filter((s) => s.record?.kind === 'isomer').length;
}
