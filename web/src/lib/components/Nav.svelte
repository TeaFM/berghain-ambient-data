<script lang="ts">
	import { activeTab, selectedArtistId } from '$lib/stores';
	import type { ViewTab } from '$lib/types';

	const tabs: { label: string; value: ViewTab }[] = [
		{ label: 'Timeline', value: 'timeline' },
		{ label: 'Artists', value: 'artists' },
		{ label: 'Events', value: 'events' },
		{ label: 'Stats', value: 'stats' }
	];

	function selectTab(tab: ViewTab) {
		$activeTab = tab;
		$selectedArtistId = null;
	}
</script>

<nav class="nav">
	{#each tabs as tab}
		<button
			class="nav-tab"
			class:active={$activeTab === tab.value}
			onclick={() => selectTab(tab.value)}
		>
			{tab.label}
		</button>
	{/each}
</nav>

<style>
	.nav {
		display: flex;
		justify-content: center;
		gap: 32px;
		padding: 16px 0;
		border-bottom: 0.5px solid var(--color-separator);
		background: var(--color-background);
	}

	.nav-tab {
		appearance: none;
		border: none;
		background: none;
		cursor: pointer;
		font-family: inherit;
		font-size: 13px;
		font-weight: 400;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		color: var(--color-text-secondary);
		padding: 4px 0;
		border-bottom: 2px solid transparent;
		transition: color 0.2s, border-color 0.2s;
	}

	.nav-tab.active {
		color: var(--color-text-primary);
		border-bottom-color: var(--color-accent);
	}
</style>
