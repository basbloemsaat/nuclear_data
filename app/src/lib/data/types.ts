import type {
	AbundanceRecord,
	DecayRecord,
	Element,
	MassRecord,
	SourceMeta,
	SpinParityRecord,
	StateRecord,
	StateRef
} from '../generated/schema';

export const FAMILIES = ['states', 'masses', 'decay', 'spin_parity', 'abundances'] as const;
export type Family = (typeof FAMILIES)[number];

export interface SourceInfo extends SourceMeta {
	families: Family[];
}

export type StateKey = `${number}-${number}-${string}`;

export function stateKey(ref: StateRef): StateKey {
	return `${ref.z}-${ref.a}-${ref.label}`;
}

/** One nuclear state, joined across the active source of every quantity family. */
export interface NuclearState {
	key: StateKey;
	ref: StateRef;
	record?: StateRecord;
	masses?: MassRecord;
	decay?: DecayRecord;
	spinParity?: SpinParityRecord;
	abundance?: AbundanceRecord;
}

export interface Nuclide {
	z: number;
	a: number;
	n: number; // derived: A − Z
	element: Element;
	/** Ground state first, then the other states in label order. */
	states: NuclearState[];
}

export type ActiveSources = Record<Family, string>;
