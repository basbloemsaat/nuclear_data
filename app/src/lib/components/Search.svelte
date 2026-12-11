<script lang="ts">
	import type { Element } from '../generated/schema';
	import type { Lang } from '../strings';
	import { strings } from '../strings';
	import { parseQuery, type SearchQuery } from '../search';

	interface Props {
		elements: Element[];
		lang: Lang;
		onsearch: (q: SearchQuery) => boolean; // false when nothing matched
	}
	let { elements, lang, onsearch }: Props = $props();
	let text = $state('');
	let failed = $state(false);

	function submit(e: SubmitEvent) {
		e.preventDefault();
		const q = parseQuery(text, elements, lang);
		failed = !q || !onsearch(q);
	}
</script>

<form role="search" onsubmit={submit}>
	<input
		type="search"
		bind:value={text}
		oninput={() => (failed = false)}
		placeholder={strings.searchPlaceholder}
		aria-label={strings.searchLabel}
		aria-invalid={failed}
	/>
	{#if failed}<span class="error" role="status">{strings.noMatches}</span>{/if}
</form>

<style>
	form {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		flex: 1;
		min-width: 12rem;
		max-width: 26rem;
	}
	input {
		flex: 1;
		font: inherit;
		padding: 0.35rem 0.6rem;
		border: 1px solid var(--border);
		border-radius: 4px;
		background: var(--input-bg);
		color: inherit;
	}
	input[aria-invalid='true'] {
		border-color: #d55e00;
	}
	.error {
		font-size: 0.8rem;
		color: #d55e00;
		white-space: nowrap;
	}
</style>
