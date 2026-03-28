<script lang="ts">
	import { activeTab, selectedArtistId, appData } from '$lib/stores';
	import ArtistList from '$lib/components/ArtistList.svelte';
	import EventList from '$lib/components/EventList.svelte';
	import ArtistDetail from '$lib/components/ArtistDetail.svelte';
</script>

{#if $selectedArtistId !== null}
	<ArtistDetail />
{:else if $activeTab === 'timeline'}
	<div class="section-title">Timeline View</div>
	<p class="body-text">2,665 events across 20 years</p>
{:else if $activeTab === 'artists'}
	<ArtistList />
{:else if $activeTab === 'events'}
	<EventList />
{:else if $activeTab === 'stats'}
	<div class="section-title">Stats View</div>
	<p class="body-text">The numbers behind the music</p>
{/if}
