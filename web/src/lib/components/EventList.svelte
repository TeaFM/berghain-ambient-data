<script lang="ts">
	import { appData, selectedArtistId } from '$lib/stores';
	import type { Event } from '$lib/types';
	import EventRow from './EventRow.svelte';

	type EventType = 'all' | 'klubnacht' | 'recurring' | 'oneoff';

	let selectedYear = $state('all');
	let selectedType = $state<EventType>('all');
	let search = $state('');

	const typeFilters: { label: string; value: EventType }[] = [
		{ label: 'ALL', value: 'all' },
		{ label: 'KLUBNACHT', value: 'klubnacht' },
		{ label: 'RECURRING', value: 'recurring' },
		{ label: 'ONE-OFF', value: 'oneoff' }
	];

	const years: string[] = ['all'];
	for (let y = 2006; y <= 2026; y++) years.push(String(y));

	let filtered = $derived.by(() => {
		const data = $appData;
		if (!data) return [];

		// Reverse for newest-first
		let events: Event[] = [...data.events].reverse();

		// Year filter
		if (selectedYear !== 'all') {
			events = events.filter((e) => e.date.startsWith(selectedYear));
		}

		// Type filter
		if (selectedType !== 'all') {
			events = events.filter((e) => e.type === selectedType);
		}

		// Search filter
		if (search.trim()) {
			const q = search.trim().toLowerCase();
			events = events.filter((e) => {
				if (e.name.toLowerCase().includes(q)) return true;
				// Check artist names
				for (const aid of e.artistIds) {
					const artist = data.artistById.get(aid);
					if (artist && artist.name.toLowerCase().includes(q)) return true;
				}
				return false;
			});
		}

		return events;
	});

	function handleArtistClick(id: number) {
		$selectedArtistId = id;
	}
</script>

<div class="event-list">
	<div class="filter-bar">
		<select class="year-select mono" bind:value={selectedYear}>
			{#each years as y}
				<option value={y}>{y === 'all' ? 'All years' : y}</option>
			{/each}
		</select>

		<div class="type-filters">
			{#each typeFilters as tf}
				<button
					class="type-chip"
					class:active={selectedType === tf.value}
					onclick={() => (selectedType = tf.value)}
				>
					{tf.label}
				</button>
			{/each}
		</div>

		<input
			class="search-input mono"
			type="text"
			placeholder="Search events or artists..."
			bind:value={search}
		/>
	</div>

	<div class="caption result-count">{filtered.length} events</div>

	<div class="scroll-area">
		{#if $appData}
			{#each filtered as event (event.id)}
				<EventRow {event} artistById={$appData.artistById} onArtistClick={handleArtistClick} />
			{/each}
		{/if}
	</div>
</div>

<style>
	.event-list {
		display: flex;
		flex-direction: column;
		height: 100%;
	}

	.filter-bar {
		display: flex;
		align-items: center;
		gap: 16px;
		padding: 12px 0;
		border-bottom: 0.5px solid var(--color-separator);
		flex-wrap: wrap;
	}

	.year-select {
		appearance: none;
		background: var(--color-surface);
		border: 1px solid var(--color-separator);
		border-radius: 0;
		padding: 4px 8px;
		font-family: 'SF Mono', ui-monospace, monospace;
		font-size: 12px;
		letter-spacing: 0.02em;
		color: var(--color-text-primary);
		cursor: pointer;
	}

	.type-filters {
		display: flex;
		gap: 0;
	}

	.type-chip {
		appearance: none;
		background: none;
		border: 1px solid var(--color-separator);
		border-radius: 0;
		padding: 4px 10px;
		font-family: inherit;
		font-size: 11px;
		font-weight: 400;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		color: var(--color-text-secondary);
		cursor: pointer;
		transition: color 0.2s, border-color 0.2s;
	}

	.type-chip + .type-chip {
		border-left: none;
	}

	.type-chip.active {
		color: var(--color-text-primary);
		border-color: var(--color-accent);
	}

	.search-input {
		flex-grow: 1;
		min-width: 180px;
		appearance: none;
		background: var(--color-surface);
		border: 1px solid var(--color-separator);
		border-radius: 0;
		padding: 4px 8px;
		font-family: 'SF Mono', ui-monospace, monospace;
		font-size: 12px;
		letter-spacing: 0.02em;
		color: var(--color-text-primary);
	}

	.search-input::placeholder {
		color: var(--color-text-tertiary);
	}

	.result-count {
		padding: 8px 0 4px;
		color: var(--color-text-tertiary);
	}

	.scroll-area {
		flex-grow: 1;
		overflow-y: auto;
		max-height: calc(100vh - 260px);
	}
</style>
