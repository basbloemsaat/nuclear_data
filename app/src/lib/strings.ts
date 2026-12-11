// Every user-facing string, in one place so translations can be added later (round 3, Q9).
export const strings = {
	appTitle: 'Nuclear data',
	searchPlaceholder: 'Search: Am-242m, 242mAm, americium 242, Z=95',
	searchLabel: 'Search for a nuclide',
	noMatches: 'No matching nuclide',
	colouring: 'Cell colouring',
	colourings: {
		decay: 'Primary decay mode',
		halflife: 'Half-life'
	},
	sources: 'Sources',
	sourcesTitle: 'Data sources',
	activeSources: 'Active sources',
	preset: 'Preset',
	customPreset: 'Custom',
	families: {
		states: 'Nuclear states',
		masses: 'Masses',
		decay: 'Half-lives and decay modes',
		spin_parity: 'Spin and parity',
		abundances: 'Isotopic abundances'
	},
	license: 'License',
	codeLicense: 'Code: MIT license.',
	referenceData: 'Element names and symbols',
	legend: 'Legend',
	derivedNote: 'Derived value: computed from the active sources.',
	estimateNote: 'Systematic estimate (#): estimated from trends, not measured.',
	noData: 'No data in the active source',
	hatched: 'Hatched: systematic estimate or not observed',
	stable: 'Stable',
	particleUnstable: 'Particle unstable',
	categories: {
		'beta-minus': 'β⁻',
		'beta-plus': 'β⁺ / EC',
		alpha: 'α',
		it: 'Internal transition',
		sf: 'Spontaneous fission',
		proton: 'Proton emission',
		neutron: 'Neutron emission',
		other: 'Other'
	},
	panel: {
		close: 'Close',
		showSource: 'Show source text',
		z: 'Z',
		n: 'N',
		a: 'A',
		derived: 'derived',
		groundState: 'Ground state',
		kinds: {
			ground: 'Ground state',
			isomer: 'Isomer',
			excited_level: 'Excited level',
			resonance: 'Resonance',
			ias: 'Isobaric analogue state'
		},
		existence: {
			established: '',
			uncertain: 'Existence uncertain',
			disproved: 'Reported non-existent'
		},
		excitationEnergy: 'Excitation energy',
		massExcess: 'Mass excess',
		halfLife: 'Half-life',
		halfLifeLimit: 'Experimental limit',
		decayModes: 'Decay modes',
		notObserved: 'allowed, not observed',
		intensityUnknown: 'observed, intensity unknown',
		toDaughters: 'to daughter',
		spinParity: 'Spin and parity',
		measured: 'directly measured',
		isospin: 'Isospin',
		fragmented: 'fragmented state',
		abundance: 'Isotopic abundance',
		discovered: 'Discovered',
		primaryMode: 'Primary decay mode',
		primaryBasisLargest: 'largest branching ratio',
		primaryBasisFirst: 'first listed mode (no branching ratios)',
		sourceDetails: 'Source-specific details',
		missing: '—',
		missingTitle: 'Not given by the active source',
		from: 'from',
		select: 'Select',
		stbl: 'stable',
		'p-unst': 'particle unstable'
	},
	chart: {
		label: 'Segrè chart of the nuclides: N horizontally, Z vertically. Use the arrow keys to pan and + / − to zoom.',
		loading: 'Loading data…',
		loadError: 'Could not load data'
	}
} as const;

export type Lang = 'en';
export const lang: Lang = 'en';
