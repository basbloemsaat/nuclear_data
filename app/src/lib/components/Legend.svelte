<script lang="ts">
	import { HALF_LIFE_RANGE, HALF_LIFE_TICKS, legendEntries, viridis } from '../chart/colourings';
	import { strings } from '../strings';
	import type { Colouring } from '../url';

	let { colouring }: { colouring: Colouring } = $props();
	const gradient = Array.from({ length: 9 }, (_, i) => viridis(i / 8)).join(',');
	const [lo, hi] = HALF_LIFE_RANGE;
</script>

<details class="legend" open aria-label={strings.legend}>
	<summary>{strings.colourings[colouring]} <small title={strings.derivedNote}>({strings.panel.derived})</small></summary>
	{#if colouring === 'halflife'}
		<div class="scale">
			<div class="bar" style:background="linear-gradient(to right,{gradient})"></div>
			{#each HALF_LIFE_TICKS as [x, label] (label)}
				<span class="tick" style:left="{((x - lo) / (hi - lo)) * 100}%">{label}</span>
			{/each}
		</div>
	{/if}
	<ul>
		{#each legendEntries(colouring) as e (e.label)}
			<li>
				<span class="swatch" class:hatched={e.hatched} style:background-color={e.fill}></span>
				{e.label}
			</li>
		{/each}
	</ul>
</details>

<style>
	.legend {
		font-size: 0.8rem;
	}
	summary {
		font-size: 0.85rem;
		font-weight: 600;
		cursor: pointer;
	}
	details[open] summary {
		margin-bottom: 0.4rem;
	}
	summary small {
		font-weight: normal;
		color: var(--muted);
	}
	ul {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(9.5rem, 1fr));
		gap: 0.2rem 0.6rem;
	}
	li {
		display: flex;
		align-items: center;
		gap: 0.35rem;
	}
	.swatch {
		width: 0.9rem;
		height: 0.9rem;
		flex: none;
		border: 1px solid #888;
	}
	.hatched {
		background-image: repeating-linear-gradient(-45deg, rgba(0, 0, 0, 0.55) 0 1px, transparent 1px 5px);
	}
	.scale {
		position: relative;
		height: 2.2rem;
		margin: 0 0.8rem 0.4rem;
	}
	.bar {
		height: 0.8rem;
		border: 1px solid #888;
	}
	.tick {
		position: absolute;
		top: 1rem;
		transform: translateX(-50%);
		font-size: 0.7rem;
		white-space: nowrap;
	}
</style>
