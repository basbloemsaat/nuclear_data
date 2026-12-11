<script lang="ts">
	// One evaluated value in compact notation, with estimates marked and the raw source text on request.
	import { formatValue, formatUnit } from '../format';
	import type { Value } from '../generated/schema';
	import { strings } from '../strings';

	interface Props {
		value: Value | null | undefined;
		unit?: string;
		showSource: boolean;
		raw?: string; // overrides value.raw when the source field is wider than the value
	}
	let { value, unit, showSource, raw }: Props = $props();
</script>

{#if value}
	<span class="value" class:estimate={value.estimate} title={value.estimate ? strings.estimateNote : undefined}
		>{formatValue(value)}{#if unit}&nbsp;{formatUnit(unit)}{/if}</span
	>{#if showSource}<code class="raw">{raw ?? value.raw}</code>{/if}
{:else}
	<span class="missing" title={strings.panel.missingTitle}>{strings.panel.missing}</span>
{/if}

<style>
	.value {
		font-variant-numeric: tabular-nums;
	}
	.estimate {
		font-style: italic;
		text-decoration: underline dotted;
	}
	.missing {
		color: var(--muted);
	}
	.raw {
		margin-left: 0.5em;
		padding: 0 0.3em;
		font-size: 0.85em;
		background: var(--code-bg);
		border-radius: 3px;
		white-space: pre;
	}
</style>
