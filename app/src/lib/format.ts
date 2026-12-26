// Displays structured values in compact notation, e.g. 609.8(6) s (round 3, Q2).
// This only renders structured fields; it never parses evaluator notation (ADR 0001).
import type { JPi, SpinParity, Value } from './generated/schema';

const MINUS = '−';
const SUPERSCRIPT: Record<string, string> = {
	'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', '-': '⁻', '+': '⁺'
}; // prettier-ignore

/** A decimal string as digits × 10^exp, exactly. */
interface Dec {
	negative: boolean;
	digits: bigint;
	exp: number;
}

export function parseDecimal(s: string): Dec {
	const m = /^(-?)(\d+)(?:\.(\d+))?(?:[eE]([-+]?\d+))?$/.exec(s);
	if (!m) throw new Error(`not a decimal string: ${s}`);
	const frac = m[3] ?? '';
	return {
		negative: m[1] === '-',
		digits: BigInt(m[2] + frac),
		exp: -frac.length + Number(m[4] ?? 0)
	};
}

/** The mantissa as written, and its power of ten: "1.28e-7" -> ["1.28", -7]. */
function splitExponent(s: string): [string, number] {
	const m = /^(.*?)(?:[eE]([-+]?\d+))?$/.exec(s)!;
	return [m[1], Number(m[2] ?? 0)];
}

/** The uncertainty in units of the value's last digit, if it is a whole number of them. */
export function lastDigitUnits(value: string, unc: string): string | null {
	const v = parseDecimal(value);
	const u = parseDecimal(unc);
	if (u.exp >= v.exp) return (u.digits * 10n ** BigInt(u.exp - v.exp)).toString();
	const scale = 10n ** BigInt(v.exp - u.exp);
	return u.digits % scale === 0n ? (u.digits / scale).toString() : null;
}

function signed(s: string): string {
	return s.startsWith('-') ? MINUS + s.slice(1) : s;
}

function powerOfTen(exp: number): string {
	if (exp === 0) return '';
	return '×10' + String(exp).split('').map((c) => SUPERSCRIPT[c]).join('');
}

const RELATION: Record<string, string> = { '=': '', '<': '<', '>': '>', '≤': '≤', '≥': '≥', '~': '≈' };

/** Compact notation without the uncertainty, as shown in chart cells (round 4, Q2). */
export function formatBare(v: Value): string {
	if (v.value == null) return '?';
	const [mantissa, exp] = splitExponent(v.value);
	return `${RELATION[v.relation ?? '=']}${signed(mantissa)}${v.estimate ? '#' : ''}${powerOfTen(exp)}`;
}

/** Compact notation with the uncertainty: 609.8(6), 1.28(25)×10⁻⁷, 0.13(+18−8), 12#(5#). */
export function formatValue(v: Value): string {
	if (v.value == null) return '?';
	const rel = RELATION[v.relation ?? '='];
	const mark = v.estimate ? '#' : '';
	const [mantissa, exp] = splitExponent(v.value);
	const unc = (u: string) => lastDigitUnits(v.value!, u) ?? u;
	let uncText = '';
	if (v.unc != null) uncText = `(${unc(v.unc)}${mark})`;
	else if (v.unc_plus != null && v.unc_minus != null)
		uncText = `(+${unc(v.unc_plus)}${MINUS}${unc(v.unc_minus)})`;
	return `${rel}${signed(mantissa)}${mark}${uncText}${powerOfTen(exp)}`;
}

const HALF_LIFE_UNITS: Record<string, string> = { us: 'µs' };

export function formatUnit(unit: string): string {
	return HALF_LIFE_UNITS[unit] ?? unit;
}

// --- Spin and parity ---------------------------------------------------------

function parity(o: JPi): string {
	if (!o.parity) return '';
	const p = o.parity === '-' ? MINUS : '+';
	if (o.parity_estimate) return `(${p}#)`;
	return o.parity_tentative ? `(${p})` : p;
}

function spin(o: JPi): string {
	return `${o.spin_bound ?? ''}${o.spin ?? ''}`;
}

/** Parity written after a group of tentative spins: "(1,2)+" when the parity itself is firm. */
function outer(o: JPi): string | null {
	if (!o.parity || (o.parity_tentative && !o.parity_estimate)) return null;
	return parity(o);
}

export function formatSpinParity(sp: SpinParity): string {
	if (sp.same_as_alpha_parent) return 'same as α parent';
	const options = sp.options ?? [];
	const groups: string[] = [];
	let i = 0;
	while (i < options.length) {
		const o = options[i];
		if (!o.spin_tentative) {
			groups.push(spin(o) + parity(o) + (o.estimate ? '#' : ''));
			i++;
			continue;
		}
		const out = outer(o);
		const run = [o];
		i++;
		while (i < options.length && options[i].spin_tentative && outer(options[i]) === out) run.push(options[i++]);
		const inner = run.map((r) => spin(r) + (out === null ? (r.parity ? (r.parity === '-' ? MINUS : '+') : '') : ''));
		groups.push(`(${inner.join(sp.range ? ':' : ',')})${out ?? ''}`);
	}
	let text = groups.join(',');
	if (sp.measured) text += '*';
	if (sp.estimate && !options.some((o) => o.estimate)) text += '#'; // else marked per candidate: 1−#,2−#
	return text;
}

// --- Decay modes -------------------------------------------------------------

/** Decay-mode code in physics notation: B-2n -> β⁻2n, B+A -> β⁺α, 24Ne+26Ne stays. */
export function formatMode(code: string): string {
	if (code === '2G') return '2γ'; // looks like a cluster code, but is two-photon emission
	if (/^\d+[A-Z][a-z]?(\+\d+[A-Z][a-z]?)*$/.test(code)) return code.replace(/\d+/g, sup); // heavy cluster
	return code
		.replace(/B-/g, 'β⁻')
		.replace(/B\+/g, 'β⁺')
		.replace(/B(?![a-z])/g, 'β')
		.replace(/A/g, 'α');
}

function sup(digits: string): string {
	return digits
		.split('')
		.map((c) => SUPERSCRIPT[c])
		.join('');
}

/** ²⁴²ᵐAm */
export function formatStateName(a: number, symbol: string, label: string): string {
	return `${sup(String(a))}${label ? SUPERSCRIPT_LETTER[label] ?? label : ''}${symbol}`;
}

const SUPERSCRIPT_LETTER: Record<string, string> = {
	m: 'ᵐ', n: 'ⁿ', p: 'ᵖ', q: 'q', r: 'ʳ', x: 'ˣ', i: 'ⁱ', j: 'ʲ'
}; // prettier-ignore
