<script lang="ts">
	import type { Artist } from '$lib/types';

	interface Props {
		artist: Artist;
		onClick: () => void;
	}

	let { artist, onClick }: Props = $props();
</script>

<button class="pill" onclick={onClick}>
	{artist.name}
</button>

<style>
	.pill {
		display: inline-block;
		appearance: none;
		background: none;
		border: 1px solid var(--color-separator);
		border-radius: 0;
		padding: 2px 8px;
		font-family: inherit;
		font-size: 12px;
		letter-spacing: 0.02em;
		color: var(--color-text-secondary);
		cursor: pointer;
		margin: 2px;
		transition: border-color 0.2s, color 0.2s;
	}

	.pill:hover {
		border-color: var(--color-accent);
		color: var(--color-accent);
	}
</style>
