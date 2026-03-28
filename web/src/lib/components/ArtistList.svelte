<script lang="ts">
	import { appData, selectedArtistId } from '$lib/stores';
	import { getTier } from '$lib/types';
	import FilterChips from './FilterChips.svelte';
	import ArtistRow from './ArtistRow.svelte';

	let searchText = $state('');
	let activeFilters = $state(new Set<string>());
	let sortBy = $state<'appearances' | 'az' | 'first' | 'last'>('appearances');

	function toggleFilter(id: string) {
		const next = new Set(activeFilters);
		if (next.has(id)) next.delete(id);
		else next.add(id);
		activeFilters = next;
	}

	const filteredArtists = $derived.by(() => {
		const artists = $appData?.artists ?? [];
		const query = searchText.toLowerCase();

		let result = artists;

		// Search filter
		if (query) {
			result = result.filter((a) => a.name.toLowerCase().includes(query));
		}

		// Tier filter
		if (activeFilters.size > 0) {
			result = result.filter((a) => activeFilters.has(getTier(a.gigs)));
		}

		// Sort
		switch (sortBy) {
			case 'appearances':
				result = [...result].sort((a, b) => b.gigs - a.gigs);
				break;
			case 'az':
				result = [...result].sort((a, b) => a.name.localeCompare(b.name));
				break;
			case 'first':
				result = [...result].sort((a, b) => (a.firstDate ?? '').localeCompare(b.firstDate ?? ''));
				break;
			case 'last':
				result = [...result].sort((a, b) => (b.lastDate ?? '').localeCompare(a.lastDate ?? ''));
				break;
		}

		return result;
	});
</script>

<div class="artist-list">
	<input
		class="search-input"
		type="text"
		placeholder="Search artists..."
		bind:value={searchText}
	/>

	<div class="toolbar">
		<FilterChips {activeFilters} onToggle={toggleFilter} />
		<select class="sort-select" bind:value={sortBy}>
			<option value="appearances">Appearances</option>
			<option value="az">A–Z</option>
			<option value="first">First appearance</option>
			<option value="last">Last appearance</option>
		</select>
	</div>

	<div class="list-scroll">
		{#each filteredArtists as artist (artist.id)}
			<ArtistRow
				{artist}
				highlighted={$selectedArtistId === artist.id}
				onClick={() => ($selectedArtistId = artist.id)}
			/>
		{/each}
	</div>
</div>

<style>
	.artist-list {
		display: flex;
		flex-direction: column;
		gap: 12px;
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

	.toolbar {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 16px;
		flex-wrap: wrap;
	}

	.sort-select {
		appearance: none;
		border: 1px solid var(--color-separator);
		border-radius: 0;
		background: transparent;
		color: var(--color-text-secondary);
		font-family: inherit;
		font-size: 12px;
		letter-spacing: 0.03em;
		text-transform: uppercase;
		padding: 4px 12px;
		cursor: pointer;
		outline: none;
	}

	.list-scroll {
		max-height: calc(100vh - 200px);
		overflow-y: auto;
	}
</style>
