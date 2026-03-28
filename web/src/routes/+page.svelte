<script lang="ts">
	import { activeTab, selectedArtistId, appData } from '$lib/stores';
</script>

{#if $selectedArtistId !== null}
	<div class="section-title">Artist Detail (coming soon)</div>
{:else if $activeTab === 'timeline'}
	<div class="section-title">Timeline View</div>
	<p class="body-text">2,665 events across 20 years</p>
{:else if $activeTab === 'artists'}
	<div class="section-title">Artists View</div>
	<p class="body-text">4,357 unique artists</p>
{:else if $activeTab === 'events'}
	<div class="section-title">Events View</div>
	<p class="body-text">Every event since 2006</p>
{:else if $activeTab === 'stats'}
	<div class="section-title">Stats View</div>
	<p class="body-text">The numbers behind the music</p>
{/if}
