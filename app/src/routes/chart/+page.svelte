<script lang="ts">
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { onMount } from 'svelte';
	import Chart from '#lib/chart/Chart.svelte';
	import DetailPanel from '#lib/components/DetailPanel.svelte';
	import Legend from '#lib/components/Legend.svelte';
	import Search from '#lib/components/Search.svelte';
	import SourcesPanel from '#lib/components/SourcesPanel.svelte';
	import { halfLifeSeconds } from '#lib/derive.ts';
	import { loadDataset, loadElements, loadSources, type Dataset } from '#lib/data/load.ts';
	import type { ActiveSources, Nuclide, SourceInfo, StateKey } from '#lib/data/types.ts';
	import type { ElementsFile } from '#lib/generated/schema.ts';
	import type { SearchQuery } from '#lib/search.ts';
	import { lang, strings } from '#lib/strings.ts';
	import {
		COLOURINGS,
		availablePresets,
		parseViewState,
		serializeViewState,
		type Colouring,
		type Preset,
		type Viewport
	} from '#lib/url.ts';

	let available = $state<SourceInfo[]>([]);
	let elements = $state<ElementsFile | null>(null);
	let presets = $state<Preset[]>([]);
	let dataset = $state<Dataset | null>(null);
	let error = $state<string | null>(null);

	let sources = $state<ActiveSources | null>(null);
	let colouring = $state<Colouring>('decay');
	let selected = $state<StateKey | null>(null);
	let viewport = $state<Viewport | null>(null);
	let sourcesOpen = $state(false);

	onMount(async () => {
		try {
			[available, elements] = await Promise.all([loadSources(), loadElements()]);
			presets = availablePresets(available);
			const state = parseViewState(page.url.searchParams, presets, presets[0]);
			sources = state.sources;
			colouring = state.colouring;
			selected = state.selected;
			viewport = state.viewport;
		} catch (e) {
			error = String(e);
		}
	});

	// Load the active sources' files whenever the choice changes. Nothing is ever
	// filled in from another source (ADR 0002).
	$effect(() => {
		if (!sources || !elements) return;
		const active = $state.snapshot(sources) as ActiveSources;
		// A slow load must not overwrite the sources chosen after it.
		let current = true;
		loadDataset(active, available, elements).then(
			(d) => current && (dataset = d),
			(e) => current && (error = String(e))
		);
		return () => (current = false);
	});

	// Keep the URL in step with the view (ADR 0006). Viewport changes are debounced.
	let urlTimer: ReturnType<typeof setTimeout> | undefined;
	$effect(() => {
		if (!sources || presets.length === 0) return;
		const params = serializeViewState(
			{ sources: $state.snapshot(sources) as ActiveSources, colouring, selected, viewport: $state.snapshot(viewport) },
			presets
		);
		clearTimeout(urlTimer);
		urlTimer = setTimeout(() => {
			const url = new URL(page.url.href);
			url.search = params.toString();
			if (url.search !== page.url.search) goto(url, { shallow: true, replace: true, state: {} });
		}, 300);
		// Leaving for another page must not write the chart's view into that page's URL.
		return () => clearTimeout(urlTimer);
	});

	const nuclides = $derived(dataset ? [...dataset.nuclides.values()] : []);
	const selectedState = $derived(selected && dataset ? dataset.states.get(selected) : undefined);
	const selectedNuclide = $derived(
		selectedState && dataset ? dataset.nuclides.get(`${selectedState.ref.z}-${selectedState.ref.a}`) : undefined
	);

	function selectNuclide(n: Nuclide) {
		selected = n.states[0].key;
	}

	/** Search lands on the matching state, or for Z/N/A alone on the longest-lived nuclide. */
	function search(q: SearchQuery): boolean {
		if (!dataset) return false;
		let target: StateKey | undefined;
		if (q.z !== undefined && q.a !== undefined) {
			const key = `${q.z}-${q.a}-${q.label ?? ''}` as StateKey;
			if (dataset.states.has(key)) target = key;
		} else {
			const candidates = nuclides.filter(
				(n) => (q.z === undefined || n.z === q.z) && (q.n === undefined || n.n === q.n) && (q.a === undefined || n.a === q.a)
			);
			const lifetime = (n: Nuclide) => {
				const h = n.states[0].decay?.half_life;
				return h?.kind === 'stbl' ? Infinity : (halfLifeSeconds(h)?.value ?? -Infinity);
			};
			candidates.sort((x, y) => lifetime(y) - lifetime(x));
			target = candidates[0]?.states[0].key;
		}
		if (!target) return false;
		selected = target;
		const s = dataset.states.get(target)!;
		viewport = { n: s.ref.a - s.ref.z, z: s.ref.z, cell: Math.max(viewport?.cell ?? 0, 60) };
		return true;
	}
</script>

<svelte:head>
	<title>{selectedNuclide ? `${selectedNuclide.a}${selectedNuclide.element.symbol} · ` : ''}{strings.chartTitle} · {strings.appTitle}</title>
</svelte:head>

<div class="app" class:with-panel={!!selectedNuclide}>
	<header>
		<a class="home" href={resolve('/')}>{strings.appTitle}</a>
		<h1>{strings.chartTitle}</h1>
		{#if elements}<Search elements={elements.elements} {lang} onsearch={search} />{/if}
		<label class="colouring">
			{strings.colouring}
			<select bind:value={colouring}>
				{#each COLOURINGS as c (c)}<option value={c}>{strings.colourings[c]}</option>{/each}
			</select>
		</label>
		<button class="sources-button" onclick={() => (sourcesOpen = !sourcesOpen)} aria-expanded={sourcesOpen}>
			{strings.sources}
		</button>
	</header>

	<main>
		{#if error}
			<p class="status error">{strings.chart.loadError}: {error}</p>
		{:else if !dataset}
			<p class="status">{strings.chart.loading}</p>
		{:else}
			<Chart
				{nuclides}
				{colouring}
				selected={selectedState ? { z: selectedState.ref.z, a: selectedState.ref.a } : null}
				{viewport}
				onviewport={(v) => (viewport = v)}
				onselect={selectNuclide}
			/>
			<div class="legend"><Legend {colouring} /></div>
		{/if}
	</main>

	{#if selectedNuclide && dataset}
		<div class="detail">
			<DetailPanel
				nuclide={selectedNuclide}
				{dataset}
				{selected}
				{lang}
				onselect={(k) => (selected = k)}
				onclose={() => (selected = null)}
			/>
		</div>
	{/if}

	{#if sourcesOpen && sources && elements}
		<div class="sources-dialog" role="dialog" aria-label={strings.sourcesTitle}>
			<button class="close" onclick={() => (sourcesOpen = false)} aria-label={strings.panel.close}>×</button>
			<SourcesPanel {available} active={sources} {presets} {elements} onchange={(s) => (sources = s)} />
		</div>
	{/if}

	<footer>
		{#if dataset}
			{#each [...new Set(Object.values(dataset.sources) as SourceInfo[])] as s (s.id)}
				<span>{s.title} — <a href={s.license_url} rel="license noopener" target="_blank">{s.license}</a></span>
			{/each}
			<button class="linklike" onclick={() => (sourcesOpen = true)}>{strings.sources}</button>
		{/if}
	</footer>
</div>

<style>
	.app {
		display: grid;
		grid-template-columns: 1fr;
		grid-template-rows: auto 1fr auto;
		grid-template-areas: 'header' 'main' 'footer';
		height: 100dvh;
	}
	.app.with-panel {
		grid-template-columns: 1fr minmax(20rem, 26rem);
		grid-template-areas: 'header header' 'main detail' 'footer footer';
	}
	header {
		grid-area: header;
		display: flex;
		align-items: center;
		gap: 1rem;
		padding: 0.5rem 1rem;
		border-bottom: 1px solid var(--border);
		flex-wrap: wrap;
	}
	h1 {
		font-size: 1.1rem;
		margin: 0;
	}
	.home {
		color: var(--link);
		font-family: var(--serif);
		font-size: 1.1rem;
	}
	.colouring {
		font-size: 0.85rem;
		display: flex;
		gap: 0.4rem;
		align-items: center;
	}
	select,
	button {
		font: inherit;
	}
	.sources-button {
		margin-left: auto;
	}
	main {
		grid-area: main;
		position: relative;
		min-height: 0;
	}
	.legend {
		position: absolute;
		/* Top left: the empty corner of the chart (heavy neutron-poor nuclides don't exist). */
		left: 0.75rem;
		top: 0.75rem;
		max-width: min(36rem, calc(100% - 1.5rem));
		padding: 0.5rem 0.75rem;
		background: color-mix(in srgb, var(--panel-bg) 97%, transparent);
		border: 1px solid var(--border);
		border-radius: 6px;
	}
	.detail {
		grid-area: detail;
		min-height: 0;
		border-left: 1px solid var(--border);
	}
	.status {
		padding: 2rem;
		color: var(--muted);
	}
	.error {
		color: #d55e00;
	}
	.sources-dialog {
		position: fixed;
		top: 3.5rem;
		right: 1rem;
		width: min(30rem, calc(100vw - 2rem));
		max-height: calc(100dvh - 6rem);
		overflow-y: auto;
		padding: 0.5rem 1rem 1rem;
		background: var(--panel-bg);
		border: 1px solid var(--border);
		border-radius: 8px;
		box-shadow: 0 8px 30px rgba(0, 0, 0, 0.25);
		z-index: 10;
	}
	.close {
		float: right;
		font-size: 1.4rem;
		border: none;
		background: none;
		cursor: pointer;
		color: inherit;
	}
	footer {
		grid-area: footer;
		display: flex;
		gap: 1rem;
		flex-wrap: wrap;
		padding: 0.3rem 1rem;
		font-size: 0.75rem;
		color: var(--muted);
		border-top: 1px solid var(--border);
	}
	footer a,
	.linklike {
		color: var(--link);
	}
	.linklike {
		border: none;
		background: none;
		padding: 0;
		cursor: pointer;
		text-decoration: underline;
		font-size: inherit;
	}

	/* Tablets in portrait and phones: the detail panel becomes a bottom sheet. */
	@media (max-width: 52rem) {
		.app.with-panel {
			grid-template-columns: 1fr;
			grid-template-rows: auto 1fr minmax(0, 45dvh) auto;
			grid-template-areas: 'header' 'main' 'detail' 'footer';
		}
		.detail {
			border-left: none;
			border-top: 1px solid var(--border);
		}
		.legend {
			font-size: 0.9em;
		}
	}
</style>
