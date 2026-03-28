<script lang="ts">
	import type { Event, Artist } from '$lib/types';
	import ArtistPill from './ArtistPill.svelte';

	interface Props {
		event: Event;
		artistById: Map<number, Artist>;
		onArtistClick: (id: number) => void;
	}

	let { event, artistById, onArtistClick }: Props = $props();
	let expanded = $state(false);

	function toggle() {
		expanded = !expanded;
	}
</script>

<div class="event-row">
	<button class="collapsed-row" onclick={toggle}>
		<span class="mono caption date">{event.dateDisplay}</span>
		<span class="card-title name">{event.name}</span>
		<span class="mono count">{event.artistIds.length}</span>
	</button>

	{#if expanded}
		<div class="expanded">
			<div class="artists">
				{#each event.artistIds as aid}
					{@const artist = artistById.get(aid)}
					{#if artist}
						<ArtistPill {artist} onClick={() => onArtistClick(aid)} />
					{/if}
				{/each}
			</div>
			<a href={event.url} target="_blank" rel="noopener noreferrer" class="caption ra-link">RA &rarr;</a>
		</div>
	{/if}
</div>

<style>
	.event-row {
		border-bottom: 0.5px solid var(--color-separator);
		padding: 8px 0;
	}

	.collapsed-row {
		display: flex;
		align-items: baseline;
		width: 100%;
		appearance: none;
		background: none;
		border: none;
		cursor: pointer;
		font-family: inherit;
		text-align: left;
		padding: 0;
	}

	.date {
		width: 140px;
		flex-shrink: 0;
		color: var(--color-text-secondary);
	}

	.name {
		flex-grow: 1;
	}

	.count {
		width: 40px;
		text-align: right;
		color: var(--color-text-tertiary);
		flex-shrink: 0;
	}

	.expanded {
		padding-left: 140px;
		padding-bottom: 12px;
		padding-top: 8px;
	}

	.artists {
		display: flex;
		flex-wrap: wrap;
	}

	.ra-link {
		display: inline-block;
		margin-top: 8px;
		color: var(--color-text-tertiary);
		text-decoration: none;
		transition: color 0.2s;
	}

	.ra-link:hover {
		color: var(--color-accent);
	}
</style>
