<script lang="ts">
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { onMount } from 'svelte';
	import ChartFigure from '#lib/chart/ChartFigure.svelte';
	import { cellStyle, legendEntries } from '#lib/chart/colourings.ts';
	import { loadDataset, loadElements } from '#lib/data/load.ts';
	import type { Nuclide } from '#lib/data/types.ts';
	import { strings } from '#lib/strings.ts';
	import { availablePresets, hasViewState } from '#lib/url.ts';

	let { data } = $props();

	const preset = $derived(availablePresets(data.sources)[0]);
	const used = $derived(data.sources.filter((s) => Object.values(preset.sources).includes(s.id)));

	let nuclides = $state.raw<Nuclide[]>([]);
	let failed = $state(false);

	/** Only what the figure shows; the chart page has the full legend. */
	const legend = $derived.by(() => {
		const styles = nuclides.map((n) => cellStyle(n, 'decay'));
		return legendEntries('decay').filter((e) =>
			styles.some((s) => (e.hatched ? s.hatched : s.fill === e.fill))
		);
	});

	onMount(async () => {
		if (hasViewState(page.url.searchParams)) {
			await goto(resolve('/chart') + page.url.search, { replace: true });
			return;
		}
		try {
			// The chart page uses the same files, so they are already cached when it opens.
			const dataset = await loadDataset(preset.sources, data.sources, await loadElements());
			nuclides = [...dataset.nuclides.values()];
		} catch {
			failed = true; // The text and the link to the chart still work.
		}
	});
</script>

<svelte:head>
	<title>{strings.appTitle}</title>
</svelte:head>

<div class="page">
	<header>
		<h1>{strings.appTitle}</h1>
		<p class="subtitle">{strings.home.subtitle}</p>
	</header>

	<main>
		<p class="abstract">{strings.home.abstract}</p>

		<section>
			<h2><a href={resolve('/chart')}>{strings.chartTitle}</a></h2>
			<p>
				{strings.home.chartDescription}
				<a class="open" href={resolve('/chart')}>{strings.home.openChart}&nbsp;→</a>
			</p>

			{#if !failed}
				<figure>
					<!-- The heading and text link already lead here; keep this one out of the tab order. -->
					<a class="plate" href={resolve('/chart')} tabindex="-1"><ChartFigure {nuclides} /></a>
					<figcaption>
						<b>{strings.home.figureLabel}</b>
						{strings.home.figureCaption}
						{strings.home.figureData}
						{used.map((s) => s.title).join(', ')}.
						<ul>
							{#each legend as e (e.label)}
								<li>
									<span class="swatch" class:hatched={e.hatched} style:background-color={e.fill}></span>
									{e.label}
								</li>
							{/each}
						</ul>
					</figcaption>
				</figure>
			{/if}
		</section>
	</main>

	<footer>
		<h2>{strings.home.references}</h2>
		{#each used as s (s.id)}
			<p>
				{s.citation}.
				<a href={s.upstream_url} rel="noopener" target="_blank">{s.title}</a>,
				<a href={s.license_url} rel="license noopener" target="_blank">{s.license}</a>.
			</p>
		{/each}
		<p>{strings.codeLicense}</p>
	</footer>
</div>

<style>
	.page {
		max-width: 46rem;
		margin: 0 auto;
		padding: clamp(2.5rem, 8vh, 5.5rem) 1.5rem 3rem;
		font-family: var(--serif);
		font-size: 1.0625rem;
		line-height: 1.6;
	}
	header {
		text-align: center;
	}
	h1 {
		margin: 0;
		font-size: clamp(2.4rem, 7vw, 3.4rem);
		font-weight: 400;
		line-height: 1.1;
		letter-spacing: -0.01em;
	}
	.subtitle {
		margin: 0.7rem 0 0;
		font-size: 1.2rem;
		font-style: italic;
		color: var(--muted);
		text-wrap: balance;
	}
	.abstract {
		max-width: 36rem;
		margin: 2.25rem auto 3rem;
		text-wrap: pretty;
	}
	h2 {
		margin: 0 0 0.3rem;
		font-size: 1.5rem;
		font-weight: 400;
	}
	section {
		padding-top: 1.75rem;
		border-top: 1px solid var(--border);
	}
	section p {
		margin: 0;
	}
	a {
		color: var(--link);
		text-decoration-thickness: 1px;
		text-underline-offset: 0.18em;
	}
	h2 a {
		color: inherit;
		text-decoration: none;
	}
	h2 a:hover {
		text-decoration: underline;
	}
	a:focus-visible {
		outline: 2px solid var(--link);
		outline-offset: 3px;
	}
	.open {
		white-space: nowrap;
	}
	figure {
		margin: 1.75rem 0 0;
	}
	.plate {
		display: block;
		color: var(--fg);
	}
	figcaption {
		margin-top: 0.9rem;
		font-size: 0.9rem;
		line-height: 1.5;
	}
	ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0.15rem 1rem;
		margin: 0.6rem 0 0;
		padding: 0;
		list-style: none;
		color: var(--muted);
	}
	li {
		display: flex;
		align-items: center;
		gap: 0.35rem;
	}
	.swatch {
		flex: none;
		width: 0.7rem;
		height: 0.7rem;
		border: 1px solid #888;
	}
	.hatched {
		background-image: repeating-linear-gradient(-45deg, rgba(0, 0, 0, 0.55) 0 1px, transparent 1px 4px);
	}
	footer {
		margin-top: 3rem;
		padding-top: 1.25rem;
		border-top: 1px solid var(--border);
		font-size: 0.875rem;
		color: var(--muted);
	}
	footer h2 {
		font-size: 1rem;
		color: var(--fg);
	}
	footer p {
		margin: 0 0 0.4rem;
	}
</style>
