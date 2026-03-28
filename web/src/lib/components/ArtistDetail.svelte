<script lang="ts">
	import { appData, selectedArtistId } from '$lib/stores';
	import { getTier } from '$lib/types';
	import ArtistTimeline from './ArtistTimeline.svelte';
	import CoplayGraph from './CoplayGraph.svelte';

	const artist = $derived($appData?.artistById.get($selectedArtistId!) ?? null);
	const events = $derived($appData?.eventsByArtistId.get($selectedArtistId!) ?? []);
	const sortedEvents = $derived(
		[...events].sort((a, b) => a.date.localeCompare(b.date))
	);

	const tier = $derived(artist ? getTier(artist.gigs) : 'onetimer');
	const tierLabel = $derived(
		tier === 'resident'
			? 'RESIDENT'
			: tier === 'regular'
				? 'REGULAR'
				: tier === 'guest'
					? 'GUEST'
					: 'ONE-TIMER'
	);

	const yearRange = $derived.by(() => {
		if (!artist?.firstDate || !artist?.lastDate) return '';
		const first = artist.firstDate.slice(0, 4);
		const last = artist.lastDate.slice(0, 4);
		return first === last ? first : `${first}\u2013${last}`;
	});

	function goBack() {
		$selectedArtistId = null;
	}

	function navigateToArtist(id: number) {
		$selectedArtistId = id;
	}
</script>

{#if artist && $appData}
	<div class="artist-detail">
		<button class="back-btn" onclick={goBack}>
			&larr; ARTISTS
		</button>

		<div class="header-card">
			<h1 class="artist-name">{artist.name}</h1>
			<p class="mono stats-line">
				{artist.gigs} appearances &middot; {yearRange}
			</p>
			<div class="tier-badge" class:tier-resident={tier === 'resident'}>
				{tierLabel}
			</div>
		</div>

		<div class="section">
			<div class="section-label">TIMELINE</div>
			<ArtistTimeline events={sortedEvents} />
		</div>

		<div class="section">
			<div class="section-label">CO-PLAY NETWORK</div>
			<CoplayGraph
				artistId={$selectedArtistId!}
				coplayData={$appData.coplay}
				artistById={$appData.artistById}
				onArtistClick={navigateToArtist}
			/>
		</div>

		<div class="section">
			<div class="section-label">ALL APPEARANCES</div>
			<div class="event-list">
				{#each sortedEvents as event (event.id)}
					<div class="event-item">
						<span class="mono caption event-date">{event.dateDisplay}</span>
						<span class="body-text event-name">{event.name}</span>
					</div>
				{/each}
			</div>
		</div>
	</div>
{/if}

<style>
	.artist-detail {
		display: flex;
		flex-direction: column;
		gap: 32px;
	}

	.back-btn {
		appearance: none;
		background: none;
		border: none;
		color: var(--color-text-secondary);
		font-family: inherit;
		font-size: 12px;
		font-weight: 400;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		cursor: pointer;
		padding: 0;
		text-align: left;
		transition: color 0.15s;
	}

	.back-btn:hover {
		color: var(--color-text-primary);
	}

	.header-card {
		padding: 32px 0;
		border-bottom: 0.5px solid var(--color-separator);
	}

	.artist-name {
		font-weight: 300;
		font-size: 36px;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		line-height: 1.1;
		margin-bottom: 8px;
	}

	.stats-line {
		color: var(--color-text-secondary);
		margin-bottom: 12px;
	}

	.tier-badge {
		font-size: 11px;
		font-weight: 400;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--color-text-tertiary);
		border-left: 2px solid var(--color-text-tertiary);
		padding-left: 8px;
		display: inline-block;
	}

	.tier-badge.tier-resident {
		color: var(--color-accent);
		border-left-color: var(--color-accent);
	}

	.section {
		display: flex;
		flex-direction: column;
		gap: 12px;
	}

	.section-label {
		font-size: 11px;
		font-weight: 400;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--color-text-tertiary);
	}

	.event-list {
		display: flex;
		flex-direction: column;
		max-height: 400px;
		overflow-y: auto;
	}

	.event-item {
		display: flex;
		align-items: baseline;
		gap: 16px;
		padding: 6px 0;
		border-bottom: 0.5px solid var(--color-separator);
	}

	.event-date {
		flex-shrink: 0;
		width: 140px;
		color: var(--color-text-secondary);
	}

	.event-name {
		flex: 1;
		min-width: 0;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
</style>
