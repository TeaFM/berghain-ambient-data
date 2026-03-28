<script lang="ts">
	import { activeTab, selectedArtistId, appData } from '$lib/stores';
	import ArtistList from '$lib/components/ArtistList.svelte';
	import EventList from '$lib/components/EventList.svelte';
	import ArtistDetail from '$lib/components/ArtistDetail.svelte';
	import Timeline from '$lib/components/Timeline.svelte';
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
	<div class="section-title">Stats View</div>
	<p class="body-text">The numbers behind the music</p>
{/if}
