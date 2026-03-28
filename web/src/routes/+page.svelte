<script lang="ts">
	import { activeTab, selectedArtistId, appData } from '$lib/stores';
	import ArtistList from '$lib/components/ArtistList.svelte';
</script>

{#if $selectedArtistId !== null}
	<div class="section-title">Artist Detail (coming soon)</div>
{:else if $activeTab === 'timeline'}
	<div class="section-title">Timeline View</div>
	<p class="body-text">2,665 events across 20 years</p>
{:else if $activeTab === 'artists'}
	<ArtistList />
{:else if $activeTab === 'events'}
	<div class="section-title">Events View</div>
	<p class="body-text">Every event since 2006</p>
{:else if $activeTab === 'stats'}
	<div class="section-title">Stats View</div>
	<p class="body-text">The numbers behind the music</p>
{/if}
