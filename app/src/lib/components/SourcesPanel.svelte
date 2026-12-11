<script lang="ts">
	// Active sources per quantity family, their citations and licenses (round 1 Q7, ADR 0002).
	import type { ElementsFile } from '../generated/schema';
	import type { ActiveSources, Family, SourceInfo } from '../data/types';
	import { FAMILIES } from '../data/types';
	import { strings } from '../strings';
	import { matchingPreset, type Preset } from '../url';

	interface Props {
		available: SourceInfo[];
		active: ActiveSources;
		presets: Preset[];
		elements: ElementsFile;
		onchange: (sources: ActiveSources) => void;
	}
	let { available, active, presets, elements, onchange }: Props = $props();

	const preset = $derived(matchingPreset(active, presets)?.id ?? '');
	const used = $derived([...new Set(FAMILIES.map((f) => active[f]))].map((id) => available.find((s) => s.id === id)!));

	function setFamily(f: Family, id: string) {
		onchange({ ...active, [f]: id });
	}
	function setPreset(id: string) {
		const p = presets.find((x) => x.id === id);
		if (p) onchange({ ...p.sources });
	}
</script>

<section class="sources">
	<h2>{strings.activeSources}</h2>
	<label>
		{strings.preset}
		<select value={preset} onchange={(e) => setPreset(e.currentTarget.value)}>
			{#if !preset}<option value="">{strings.customPreset}</option>{/if}
			{#each presets as p (p.id)}<option value={p.id}>{available.find((s) => s.id === p.id)?.title ?? p.id}</option>{/each}
		</select>
	</label>
	<table>
		<tbody>
			{#each FAMILIES as f (f)}
				<tr>
					<th scope="row">{strings.families[f]}</th>
					<td>
						<select value={active[f]} onchange={(e) => setFamily(f, e.currentTarget.value)}>
							{#each available.filter((s) => s.families.includes(f)) as s (s.id)}
								<option value={s.id}>{s.title}</option>
							{/each}
						</select>
					</td>
				</tr>
			{/each}
		</tbody>
	</table>

	<h2>{strings.sourcesTitle}</h2>
	{#each used as s (s.id)}
		<article>
			<h3>{s.title} <small>({s.kind})</small></h3>
			<p>{s.citation}</p>
			<p>
				{strings.license}: <a href={s.license_url} rel="license noopener" target="_blank">{s.license}</a> ·
				<a href={s.upstream_url} rel="noopener" target="_blank">{s.upstream_url}</a>
			</p>
			<p class="hash">SHA-256 {s.input_sha256}</p>
		</article>
	{/each}
	<article>
		<h3>{strings.referenceData}</h3>
		<p>{elements.citation}</p>
	</article>
	<p class="code">{strings.codeLicense}</p>
</section>

<style>
	.sources {
		font-size: 0.85rem;
	}
	h2 {
		font-size: 1rem;
		margin: 0.75rem 0 0.4rem;
	}
	h3 {
		font-size: 0.9rem;
		margin: 0.5rem 0 0.2rem;
	}
	h3 small {
		font-weight: normal;
		color: var(--muted);
	}
	p {
		margin: 0.2rem 0;
	}
	table {
		border-collapse: collapse;
		margin-top: 0.4rem;
	}
	th {
		text-align: left;
		font-weight: normal;
		padding: 0.15rem 0.75rem 0.15rem 0;
	}
	select {
		font: inherit;
	}
	a {
		color: var(--link);
		word-break: break-all;
	}
	.hash {
		font-family: ui-monospace, monospace;
		font-size: 0.7rem;
		color: var(--muted);
		word-break: break-all;
	}
	.code {
		color: var(--muted);
		margin-top: 0.75rem;
	}
</style>
