// Loads one JSON file per source and quantity family, the first time it is needed (ADR 0004).
// Values are never filled in from another source (ADR 0002): a nuclear state only gets
// the records that the active source for each family has.
import { asset } from '$app/paths';
import type {
	AbundancesFile,
	DecayFile,
	ElementsFile,
	MassesFile,
	SpinParityFile,
	StatesFile
} from '../generated/schema';
import { neutronNumber } from '../derive';
import type { ActiveSources, Family, NuclearState, Nuclide, SourceInfo, StateKey } from './types';
import { FAMILIES, stateKey } from './types';

interface FamilyFiles {
	states: StatesFile;
	masses: MassesFile;
	decay: DecayFile;
	spin_parity: SpinParityFile;
	abundances: AbundancesFile;
}

const cache = new Map<string, Promise<unknown>>();

function fetchJson<T>(path: string): Promise<T> {
	let p = cache.get(path);
	if (!p) {
		p = fetch(asset(path as Parameters<typeof asset>[0])).then((r) => {
			if (!r.ok) throw new Error(`${path}: HTTP ${r.status}`);
			return r.json();
		});
		p.catch(() => cache.delete(path));
		cache.set(path, p);
	}
	return p as Promise<T>;
}

export function loadSources(): Promise<SourceInfo[]> {
	return fetchJson<SourceInfo[]>('data/sources.json');
}

export function loadElements(): Promise<ElementsFile> {
	return fetchJson<ElementsFile>('data/elements.json');
}

function loadFamily<F extends Family>(source: string, family: F): Promise<FamilyFiles[F]> {
	return fetchJson<FamilyFiles[F]>(`data/${source}/${family}.json`);
}

const LABEL_ORDER = ['', 'm', 'n', 'p', 'q', 'r', 'x', 'i', 'j'];

function labelRank(label: string): number {
	const i = LABEL_ORDER.indexOf(label);
	return i === -1 ? LABEL_ORDER.length : i;
}

export interface Dataset {
	nuclides: Map<string, Nuclide>; // key "z-a"
	states: Map<StateKey, NuclearState>;
	sources: Record<Family, SourceInfo>;
	elements: ElementsFile;
}

export async function loadDataset(
	active: ActiveSources,
	available: SourceInfo[],
	elements: ElementsFile
): Promise<Dataset> {
	const sources = {} as Record<Family, SourceInfo>;
	for (const f of FAMILIES) {
		const s = available.find((x) => x.id === active[f] && x.families.includes(f));
		if (!s) throw new Error(`No source ${active[f]} for ${f}`);
		sources[f] = s;
	}
	const [states, masses, decay, spinParity, abundances] = await Promise.all([
		loadFamily(active.states, 'states'),
		loadFamily(active.masses, 'masses'),
		loadFamily(active.decay, 'decay'),
		loadFamily(active.spin_parity, 'spin_parity'),
		loadFamily(active.abundances, 'abundances')
	]);

	const byKey = new Map<StateKey, NuclearState>();
	const get = (ref: { z: number; a: number; label: string }) => {
		const key = stateKey(ref);
		let s = byKey.get(key);
		if (!s) byKey.set(key, (s = { key, ref }));
		return s;
	};
	for (const r of states.records) get(r.state).record = r;
	for (const r of masses.records) get(r.state).masses = r;
	for (const r of decay.records) get(r.state).decay = r;
	for (const r of spinParity.records) get(r.state).spinParity = r;
	for (const r of abundances.records) get(r.state).abundance = r;

	const elementByZ = new Map(elements.elements.map((e) => [e.z, e]));
	const nuclides = new Map<string, Nuclide>();
	for (const s of byKey.values()) {
		const key = `${s.ref.z}-${s.ref.a}`;
		let n = nuclides.get(key);
		if (!n) {
			const element = elementByZ.get(s.ref.z);
			if (!element) throw new Error(`No element for Z=${s.ref.z}`);
			n = { z: s.ref.z, a: s.ref.a, n: neutronNumber(s.ref.z, s.ref.a), element, states: [] };
			nuclides.set(key, n);
		}
		n.states.push(s);
	}
	for (const n of nuclides.values()) n.states.sort((x, y) => labelRank(x.ref.label) - labelRank(y.ref.label));
	return { nuclides, states: byKey, sources, elements };
}
