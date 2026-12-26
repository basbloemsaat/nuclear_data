<script lang="ts">
	let { children } = $props();
</script>

{@render children()}

<style>
	:global(:root) {
		--bg: #ffffff;
		--fg: #1b1b1b;
		--muted: #5f6368;
		--border: #d0d4d8;
		--panel-bg: #fafbfc;
		--input-bg: #ffffff;
		--code-bg: #eef0f2;
		--link: #0b5cad;
		--serif: 'Iowan Old Style', 'Palatino Linotype', Palatino, 'Book Antiqua', 'URW Palladio L', Georgia, serif;
		color-scheme: light dark;
	}
	@media (prefers-color-scheme: dark) {
		:global(:root) {
			--bg: #16181b;
			--fg: #e8e8e8;
			--muted: #a0a6ad;
			--border: #3a3f45;
			--panel-bg: #1d2024;
			--input-bg: #24282d;
			--code-bg: #2a2f35;
			--link: #7cb7ff;
		}
	}
	:global(html, body) {
		margin: 0;
		height: 100%;
		background: var(--bg);
		color: var(--fg);
		font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
	}
</style>
