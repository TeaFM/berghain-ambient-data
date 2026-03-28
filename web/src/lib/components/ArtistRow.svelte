<script lang="ts">
	import type { Artist } from '$lib/types';
	import Sparkline from './Sparkline.svelte';

	let {
		artist,
		highlighted = false,
		onClick
	}: { artist: Artist; highlighted?: boolean; onClick: () => void } = $props();
</script>

<button class="artist-row" onclick={onClick}>
	<span class="card-title name">{artist.name}</span>
	<Sparkline yearly={artist.yearly} {highlighted} />
	<span class="mono count">{artist.gigs}</span>
</button>

<style>
	.artist-row {
		display: flex;
		align-items: center;
		width: 100%;
		padding: 8px 0;
		border: none;
		border-bottom: 0.5px solid var(--color-separator);
		background: none;
		cursor: pointer;
		font-family: inherit;
		text-align: left;
		color: inherit;
		transition: background 0.1s;
	}

	.artist-row:hover {
		background: var(--color-surface);
	}

	.name {
		flex: 1;
		min-width: 0;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}

	.count {
		width: 48px;
		text-align: right;
		flex-shrink: 0;
		margin-left: 12px;
	}
</style>
