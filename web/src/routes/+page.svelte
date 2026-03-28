<script lang="ts">
	import { activeTab, selectedArtistId, appData } from '$lib/stores';
	import ArtistList from '$lib/components/ArtistList.svelte';
	import EventList from '$lib/components/EventList.svelte';
	import ArtistDetail from '$lib/components/ArtistDetail.svelte';
	import Timeline from '$lib/components/Timeline.svelte';
	import StatsView from '$lib/components/StatsView.svelte';
</script>

{#if $selectedArtistId !== null}
	<ArtistDetail />
{:else if $activeTab === 'timeline'}
	<Timeline />
{:else if $activeTab === 'artists'}
	<ArtistList />
{:else if $activeTab === 'events'}
	<EventList />
{:else if $activeTab === 'stats'}
	<StatsView />
{/if}
