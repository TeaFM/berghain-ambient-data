<script lang="ts">
	import { appData } from '$lib/stores';
	import { getTier } from '$lib/types';
	import StatCard from './StatCard.svelte';
	import BarChart from './BarChart.svelte';
	import HorizontalBarChart from './HorizontalBarChart.svelte';

	const stats = $derived($appData?.stats);
	const artists = $derived($appData?.artists ?? []);

	// Formatted stat values
	const totalEvents = $derived(stats?.totalEvents.toLocaleString() ?? '—');
	const uniqueArtists = $derived(stats?.totalArtists.toLocaleString() ?? '—');
	const totalPerformances = $derived(stats?.totalPerformances.toLocaleString() ?? '—');
	const avgLineup = $derived(
		stats ? (stats.totalPerformances / stats.totalEvents).toFixed(1) : '—'
	);

	// Chart data: events per year
	const eventsPerYear = $derived.by(() => {
		if (!stats) return [];
		return Object.entries(stats.eventsPerYear)
			.sort(([a], [b]) => a.localeCompare(b))
			.map(([label, value]) => ({ label, value }));
	});

	// Chart data: artists per year
	const artistsPerYear = $derived.by(() => {
		if (!stats) return [];
		return Object.entries(stats.artistsPerYear)
			.sort(([a], [b]) => a.localeCompare(b))
			.map(([label, value]) => ({ label, value }));
	});

	// Top 20 most booked (sort defensively — JSON may not be pre-sorted)
	const top20 = $derived(
		[...artists]
			.sort((a, b) => b.gigs - a.gigs)
			.slice(0, 20)
			.map((a) => ({ label: a.name, value: a.gigs }))
	);

	// Artist tier distribution
	const tierCounts = $derived.by(() => {
		const counts = { onetimer: 0, guest: 0, regular: 0, resident: 0 };
		for (const a of artists) {
			counts[getTier(a.gigs)]++;
		}
		return counts;
	});
</script>

{#if stats}
	<div class="stats-view">
		<!-- Row 1: Stat Cards -->
		<div class="stat-row">
			<StatCard value={totalEvents} label="total events" />
			<StatCard value={uniqueArtists} label="unique artists" />
			<StatCard value={totalPerformances} label="total performances" />
			<StatCard value={avgLineup} label="avg lineup size" />
		</div>

		<!-- Row 2: Events Per Year -->
		<section class="chart-section">
			<h2 class="section-title">Events Per Year</h2>
			<BarChart data={eventsPerYear} height={220} />
		</section>

		<!-- Row 3: Unique Artists Per Year -->
		<section class="chart-section">
			<h2 class="section-title">Unique Artists Per Year</h2>
			<BarChart data={artistsPerYear} height={220} />
		</section>

		<!-- Row 4: Top 20 Most Booked -->
		<section class="chart-section">
			<h2 class="section-title">Top 20 Most Booked</h2>
			<HorizontalBarChart data={top20} />
		</section>

		<!-- Row 5: Artist Distribution -->
		<div class="stat-row">
			<StatCard value={tierCounts.onetimer.toLocaleString()} label="one-timers" />
			<StatCard value={tierCounts.guest.toLocaleString()} label="guests" />
			<StatCard value={tierCounts.regular.toLocaleString()} label="regulars" />
			<StatCard value={tierCounts.resident.toLocaleString()} label="residents" />
		</div>
	</div>
{/if}

<style>
	.stats-view {
		max-width: 900px;
		margin: 0 auto;
		display: flex;
		flex-direction: column;
		gap: 48px;
		padding-bottom: 64px;
	}

	.stat-row {
		display: flex;
		justify-content: center;
		flex-wrap: wrap;
		gap: 8px;
	}

	.chart-section {
		display: flex;
		flex-direction: column;
		gap: 16px;
	}
</style>
