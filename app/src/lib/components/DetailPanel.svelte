<script lang="ts">
	// All nuclear states of one nuclide, every value with its source (ADR 0002, round 3 Q1–Q2).
	import { halfLifeSeconds, primaryDecayMode } from '../derive';
	import { formatMode, formatSpinParity, formatStateName, formatUnit, formatValue } from '../format';
	import type { Dataset } from '../data/load';
	import type { Family, NuclearState, Nuclide, StateKey } from '../data/types';
	import { strings } from '../strings';
	import type { Lang } from '../strings';
	import ValueText from './ValueText.svelte';

	interface Props {
		nuclide: Nuclide;
		dataset: Dataset;
		selected: StateKey | null;
		lang: Lang;
		onselect: (key: StateKey) => void;
		onclose: () => void;
	}
	let { nuclide, dataset, selected, lang, onselect, onclose }: Props = $props();
	let showSource = $state(false);

	const p = strings.panel;
	const sourceTitle = (f: Family) => dataset.sources[f].title;
	const name = $derived(nuclide.element.names[lang] ?? nuclide.element.names.en);

	function extras(s: NuclearState): [string, string][] {
		const out: [string, string][] = [];
		for (const [source, fields] of Object.entries(s.record?.extra ?? {}))
			for (const [k, v] of Object.entries(fields))
				if (v !== null && v !== false) out.push([`${source}.${k}`, String(v)]);
		return out;
	}
</script>

<aside class="panel" aria-label="{name}-{nuclide.a}">
	<header>
		<h2>
			{formatStateName(nuclide.a, nuclide.element.symbol, '')}
			<span class="name">{name}-{nuclide.a}</span>
		</h2>
		<button class="close" onclick={onclose} aria-label={p.close}>×</button>
	</header>
	<dl class="ids">
		<div><dt>{p.z}</dt><dd>{nuclide.z}</dd></div>
		<div><dt>{p.a}</dt><dd>{nuclide.a}</dd></div>
		<div title={strings.derivedNote}><dt>{p.n}</dt><dd>{nuclide.n} <small>({p.derived})</small></dd></div>
	</dl>
	<label class="toggle"><input type="checkbox" bind:checked={showSource} /> {p.showSource}</label>

	{#each nuclide.states as s (s.key)}
		{@const kind = s.record?.kind}
		{@const h = s.decay?.half_life}
		{@const primary = primaryDecayMode(s.decay)}
		<section class="state" class:selected={s.key === selected}>
			<h3>
				<button class="link" onclick={() => onselect(s.key)} aria-pressed={s.key === selected}>
					{formatStateName(nuclide.a, nuclide.element.symbol, s.ref.label)}
				</button>
				<span class="kind">{kind ? p.kinds[kind] : ''}</span>
				{#if s.record?.existence && s.record.existence !== 'established'}
					<span class="badge">{p.existence[s.record.existence]}</span>
				{/if}
			</h3>
			<dl>
				{#if s.ref.label !== ''}
					<dt>{p.excitationEnergy}</dt>
					<dd><ValueText value={s.masses?.excitation_energy_kev} unit="keV" {showSource} /></dd>
				{/if}
				<dt>{p.massExcess}</dt>
				<dd><ValueText value={s.masses?.mass_excess_kev} unit="keV" {showSource} /></dd>

				<dt>{p.halfLife}</dt>
				<dd>
					{#if !h}
						<ValueText value={null} {showSource} />
					{:else}
						{#if h.kind !== 'value'}{p[h.kind]}{/if}
						{#if h.value}<ValueText value={h.value.value} unit={h.value.unit} {showSource} raw={h.raw} />{/if}
						{#if h.limit}
							<span class="limit">({p.halfLifeLimit}: {formatValue(h.limit.value)}&nbsp;{formatUnit(h.limit.unit)})</span>
						{/if}
						{#if h.kind !== 'value' && showSource}<code class="raw">{h.raw}</code>{/if}
						{#if halfLifeSeconds(h)}
							<small class="derived" title={strings.derivedNote}>
								≈ {halfLifeSeconds(h)!.value.toPrecision(3)} s ({p.derived})
							</small>
						{/if}
					{/if}
				</dd>

				<dt>{p.decayModes}</dt>
				<dd>
					{#if s.decay?.decay_modes?.length}
						<ul class="modes">
							{#each s.decay.decay_modes as m, i (i)}
								<li>
									<span class="mode">{formatMode(m.mode)}</span>
									{#if !m.observed}<span class="note">{p.notObserved}</span>
									{:else if m.intensity?.relation === '?'}<span class="note">{p.intensityUnknown}</span>
									{:else if m.intensity}<ValueText value={m.intensity} unit="%" showSource={false} />{/if}
									{#each m.daughters ?? [] as d (d.daughter)}
										<span class="note">{p.toDaughters} {d.daughter}: {d.intensity.value}%</span>
									{/each}
									{#if showSource}<code class="raw">{m.raw}</code>{/if}
								</li>
							{/each}
						</ul>
						{#if primary}
							<small class="derived" title={strings.derivedNote}>
								{p.primaryMode}: {formatMode(primary.mode.mode)} —
								{primary.basis === 'largest-intensity' ? p.primaryBasisLargest : p.primaryBasisFirst} ({p.derived})
							</small>
						{/if}
					{:else}
						<ValueText value={null} {showSource} />
					{/if}
				</dd>

				<dt>{p.spinParity}</dt>
				<dd>
					{#if s.spinParity}
						{@const sp = s.spinParity.spin_parity}
						<span class:estimate={sp.estimate}>{formatSpinParity(sp)}</span>
						{#if sp.measured}<span class="note">{p.measured}</span>{/if}
						{#if sp.fragmented}<span class="note">{p.fragmented}</span>{/if}
						{#if sp.isospin}<span class="note">{p.isospin} T={sp.isospin}</span>{/if}
						{#if showSource}<code class="raw">{sp.raw}</code>{/if}
					{:else}
						<ValueText value={null} {showSource} />
					{/if}
				</dd>

				{#if s.abundance}
					<dt>{p.abundance}</dt>
					<dd><ValueText value={s.abundance.isotopic_abundance} unit="%" {showSource} /></dd>
				{/if}
				{#if s.record?.discovery_year}
					<dt>{p.discovered}</dt>
					<dd>{s.record.discovery_year}</dd>
				{/if}
			</dl>
			{#if extras(s).length}
				<details>
					<summary>{p.sourceDetails}</summary>
					<dl class="extra">
						{#each extras(s) as [k, v] (k)}<dt>{k}</dt><dd>{v}</dd>{/each}
					</dl>
				</details>
			{/if}
		</section>
	{/each}

	<footer class="provenance">
		{#each Object.entries(dataset.sources) as [family, src] (family)}
			<div>{strings.families[family as Family]}: {p.from} {sourceTitle(family as Family)} ({src.license})</div>
		{/each}
	</footer>
</aside>

<style>
	.panel {
		display: flex;
		flex-direction: column;
		gap: 0.5rem;
		padding: 0.75rem 1rem 1rem;
		overflow-y: auto;
		background: var(--panel-bg);
		height: 100%;
		box-sizing: border-box;
	}
	header {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
	}
	h2 {
		margin: 0;
		font-size: 1.6rem;
	}
	.name {
		font-size: 1rem;
		font-weight: normal;
		color: var(--muted);
	}
	.close {
		font-size: 1.5rem;
		border: none;
		background: none;
		cursor: pointer;
		color: inherit;
	}
	.ids {
		display: flex;
		gap: 1.25rem;
		margin: 0;
	}
	.ids div {
		display: flex;
		gap: 0.3rem;
	}
	.ids dt {
		font-weight: 600;
	}
	.ids dd {
		margin: 0;
	}
	.toggle {
		font-size: 0.85rem;
	}
	.state {
		border-top: 1px solid var(--border);
		padding-top: 0.5rem;
	}
	.state.selected {
		border-left: 3px solid #ff2d2d;
		padding-left: 0.5rem;
	}
	h3 {
		margin: 0 0 0.3rem;
		font-size: 1.05rem;
		display: flex;
		gap: 0.5rem;
		align-items: baseline;
		flex-wrap: wrap;
	}
	.link {
		font: inherit;
		font-weight: 600;
		border: none;
		background: none;
		padding: 0;
		color: var(--link);
		cursor: pointer;
	}
	.kind {
		font-weight: normal;
		color: var(--muted);
		font-size: 0.9rem;
	}
	.badge {
		font-size: 0.75rem;
		font-weight: 600;
		padding: 0.05rem 0.4rem;
		border-radius: 3px;
		background: #ffe4a8;
		color: #5c3c00;
	}
	dl {
		display: grid;
		grid-template-columns: max-content 1fr;
		gap: 0.2rem 0.75rem;
		margin: 0;
		font-size: 0.92rem;
	}
	dt {
		color: var(--muted);
	}
	dd {
		margin: 0;
	}
	.modes {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.mode {
		display: inline-block;
		min-width: 3.5em;
		font-weight: 600;
	}
	.note,
	.limit {
		color: var(--muted);
		font-size: 0.85em;
		margin-left: 0.3em;
	}
	.derived {
		display: block;
		color: var(--muted);
		font-size: 0.8em;
	}
	.estimate {
		font-style: italic;
		text-decoration: underline dotted;
	}
	.raw {
		margin-left: 0.5em;
		padding: 0 0.3em;
		font-size: 0.85em;
		background: var(--code-bg);
		border-radius: 3px;
		white-space: pre;
	}
	details {
		margin-top: 0.3rem;
		font-size: 0.85rem;
	}
	.extra {
		font-size: 0.8rem;
	}
	.provenance {
		border-top: 1px solid var(--border);
		padding-top: 0.5rem;
		font-size: 0.78rem;
		color: var(--muted);
	}
</style>
