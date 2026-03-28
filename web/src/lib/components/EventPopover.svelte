<script lang="ts">
	import type { Event, Artist } from '$lib/types';

	interface Props {
		event: Event;
		artistById: Map<number, Artist>;
		x: number;
		y: number;
		onClose: () => void;
		onArtistClick: (id: number) => void;
	}

	let { event, artistById, x, y, onClose, onArtistClick }: Props = $props();

	const artists = $derived(
		event.artistIds
			.map((id) => artistById.get(id))
			.filter((a): a is Artist => a !== undefined)
	);

	function handleKeydown(e: KeyboardEvent) {
		if (e.key === 'Escape') onClose();
	}
</script>

<svelte:window onkeydown={handleKeydown} />

<!-- svelte-ignore a11y_click_events_have_key_events -->
<!-- svelte-ignore a11y_no_static_element_interactions -->
<div class="backdrop" onclick={onClose}></div>

<div
	class="popover"
	style="left: {x}px; top: {y}px;"
>
	<div class="card-title">{event.name}</div>
	<div class="caption mono">{event.dateDisplay}</div>

	{#if artists.length > 0}
		<div class="artist-list">
			{#each artists as artist, i}
				<button
					class="artist-link"
					onclick={() => { onArtistClick(artist.id); onClose(); }}
				>{artist.name}</button>{#if i < artists.length - 1}<span class="sep">, </span>{/if}
			{/each}
		</div>
	{/if}

	{#if event.url}
		<a class="ra-link caption" href={event.url} target="_blank" rel="noopener">
			View on RA &rarr;
		</a>
	{/if}
</div>

<style>
	.backdrop {
		position: fixed;
		inset: 0;
		z-index: 99;
	}

	.popover {
		position: absolute;
		z-index: 100;
		background: var(--color-surface-elevated);
		border: 1px solid var(--color-separator);
		padding: 16px;
		max-width: 320px;
		display: flex;
		flex-direction: column;
		gap: 6px;
	}

	.artist-list {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: 0;
		margin-top: 4px;
	}

	.artist-link {
		background: none;
		border: none;
		padding: 0;
		font-family: inherit;
		font-size: 13px;
		color: var(--color-accent);
		cursor: pointer;
		text-decoration: none;
	}

	.artist-link:hover {
		text-decoration: underline;
	}

	.sep {
		font-size: 13px;
		color: var(--color-text-secondary);
		margin-right: 2px;
	}

	.ra-link {
		margin-top: 8px;
		color: var(--color-text-secondary);
		text-decoration: none;
	}

	.ra-link:hover {
		color: var(--color-text-primary);
	}
</style>
