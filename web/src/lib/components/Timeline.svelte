<script lang="ts">
	import { appData, selectedArtistId } from '$lib/stores';
	import type { Event, Artist } from '$lib/types';
	import TimelineCanvas from './TimelineCanvas.svelte';
	import EventPopover from './EventPopover.svelte';

	let searchText = $state('');
	let selectedEvent = $state<Event | null>(null);
	let popoverPosition = $state({ x: 0, y: 0 });

	const events = $derived($appData?.events ?? []);
	const artists = $derived($appData?.artists ?? []);
	const artistById = $derived($appData?.artistById ?? new Map<number, Artist>());
	const eventsByArtistId = $derived($appData?.eventsByArtistId ?? new Map<number, Event[]>());

	const matchedArtist = $derived.by(() => {
		const query = searchText.trim().toLowerCase();
		if (!query) return null;

		// Prefer startsWith match, then includes
		let best: Artist | null = null;
		for (const a of artists) {
			const lower = a.name.toLowerCase();
			if (lower.startsWith(query)) return a;
			if (!best && lower.includes(query)) best = a;
		}
		return best;
	});

	const highlightedArtistId = $derived(matchedArtist?.id ?? null);

	const matchedEventCount = $derived.by(() => {
		if (!matchedArtist) return 0;
		return eventsByArtistId.get(matchedArtist.id)?.length ?? 0;
	});

	function handleEventClick(event: Event, x: number, y: number) {
		selectedEvent = event;
		popoverPosition = { x, y };
	}

	function handlePopoverClose() {
		selectedEvent = null;
	}

	function handleArtistClick(id: number) {
		$selectedArtistId = id;
	}
</script>

<div class="timeline-view">
	<div class="search-bar">
		<input
			class="search-input"
			type="text"
			placeholder="Search artist to highlight..."
			bind:value={searchText}
		/>
		{#if matchedArtist}
			<div class="caption match-info">
				Showing {matchedEventCount} events with {matchedArtist.name}
			</div>
		{/if}
	</div>

	<TimelineCanvas
		{events}
		{highlightedArtistId}
		onEventClick={handleEventClick}
	/>

	{#if selectedEvent}
		<EventPopover
			event={selectedEvent}
			{artistById}
			x={popoverPosition.x}
			y={popoverPosition.y}
			onClose={handlePopoverClose}
			onArtistClick={handleArtistClick}
		/>
	{/if}
</div>

<style>
	.timeline-view {
		display: flex;
		flex-direction: column;
		gap: 12px;
		position: relative;
	}

	.search-bar {
		display: flex;
		flex-direction: column;
		gap: 4px;
	}

	.search-input {
		width: 100%;
		border: none;
		border-bottom: 1px solid var(--color-separator);
		background: transparent;
		color: var(--color-text-primary);
		font-family: inherit;
		font-size: 15px;
		padding: 8px 0;
		outline: none;
	}

	.search-input::placeholder {
		color: var(--color-text-tertiary);
	}

	.match-info {
		color: var(--color-accent);
	}
</style>
