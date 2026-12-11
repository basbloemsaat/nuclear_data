// Every derived value is computed here and nowhere else (ADR 0005). Derived values
// are floats with first-order uncertainty propagation, and are labelled as derived
// wherever they are shown.
import type { DecayMode, DecayRecord, HalfLife, Value } from './generated/schema';

export interface Derived {
	value: number;
	unc: number | null;
	estimate: boolean;
	relation: Value['relation'];
}

/** 1 y = 365.2422 d = 31 556 926 s (NUBASE2020, Explanation of Table I). */
const YEAR = 31_556_926;
export const SECONDS_PER_UNIT: Record<string, number> = {
	ys: 1e-24, zs: 1e-21, as: 1e-18, fs: 1e-15, ps: 1e-12, ns: 1e-9, us: 1e-6, ms: 1e-3,
	s: 1, m: 60, h: 3600, d: 86_400,
	y: YEAR, ky: 1e3 * YEAR, My: 1e6 * YEAR, Gy: 1e9 * YEAR, Ty: 1e12 * YEAR,
	Py: 1e15 * YEAR, Ey: 1e18 * YEAR, Zy: 1e21 * YEAR, Yy: 1e24 * YEAR
}; // prettier-ignore

export function neutronNumber(z: number, a: number): number {
	return a - z;
}

/** Half-life in seconds, for colouring and sorting only. Displays keep the evaluator's unit. */
export function halfLifeSeconds(h: HalfLife | null | undefined): Derived | null {
	const q = h?.value;
	if (!q || q.value.value == null) return null;
	const factor = SECONDS_PER_UNIT[q.unit];
	return {
		value: Number(q.value.value) * factor,
		unc: q.value.unc != null ? Number(q.value.unc) * factor : null,
		estimate: q.value.estimate ?? false,
		relation: q.value.relation ?? '='
	};
}

export type ModeCategory = 'beta-minus' | 'beta-plus' | 'alpha' | 'it' | 'sf' | 'proton' | 'neutron' | 'other';

/** Groups decay-mode codes for the "primary decay mode" cell colouring. */
export function modeCategory(code: string): ModeCategory {
	if (/^2?B-/.test(code)) return 'beta-minus';
	if (/^(2?B\+|EC|e\+)/.test(code)) return 'beta-plus';
	if (code === 'A') return 'alpha';
	if (code === 'IT') return 'it';
	if (code === 'SF') return 'sf';
	if (/^\d?p$/.test(code)) return 'proton';
	if (/^\d?n$/.test(code)) return 'neutron';
	return 'other';
}

export interface PrimaryDecayMode {
	mode: DecayMode;
	category: ModeCategory;
	/** How it was chosen: the largest intensity, or the first listed mode if none has one. */
	basis: 'largest-intensity' | 'first-listed';
	/** True when the chosen mode is itself an estimate or not observed. Drawn hatched. */
	estimate: boolean;
}

/** Intensities that rank: a number that is not an upper limit. */
function rankable(m: DecayMode): number | null {
	const v = m.intensity;
	if (!m.observed || !v || v.value == null || v.relation === '<' || v.relation === '≤') return null;
	return Number(v.value);
}

/**
 * The decay mode with the largest branching ratio. If no mode has a usable ratio,
 * the first mode the evaluation lists (GLOSSARY: "Primary decay mode"). A stable
 * state has none, even when the evaluation lists a mode that is energetically
 * allowed but never observed (e.g. 208Pb: `A ?`).
 */
export function primaryDecayMode(d: DecayRecord | undefined): PrimaryDecayMode | null {
	const modes = d?.decay_modes ?? [];
	if (modes.length === 0 || d?.half_life?.kind === 'stbl') return null;
	let best: DecayMode | null = null;
	let bestValue = -Infinity;
	for (const m of modes) {
		const v = rankable(m);
		if (v !== null && v > bestValue) {
			best = m;
			bestValue = v;
		}
	}
	const basis = best ? 'largest-intensity' : 'first-listed';
	const mode = best ?? modes[0];
	return {
		mode,
		category: modeCategory(mode.mode),
		basis,
		estimate: !mode.observed || (mode.intensity?.estimate ?? false)
	};
}
