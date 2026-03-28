<script lang="ts">
	import { appData } from '$lib/stores';
	import { getTier } from '$lib/types';

	let {
		activeFilters,
		onToggle
	}: { activeFilters: Set<string>; onToggle: (id: string) => void } = $props();

	const chips = [
		{ id: 'resident', label: 'Residents' },
		{ id: 'regular', label: 'Regulars' },
		{ id: 'guest', label: 'Guests' },
		{ id: 'onetimer', label: 'One-timers' }
	] as const;

	const counts = $derived.by(() => {
		const artists = $appData?.artists ?? [];
		const map: Record<string, number> = { resident: 0, regular: 0, guest: 0, onetimer: 0 };
		for (const a of artists) {
			map[getTier(a.gigs)]++;
		}
		return map;
	});
</script>

<div class="filter-chips">
	{#each chips as chip}
		<button
			class="chip"
			class:active={activeFilters.has(chip.id)}
			onclick={() => onToggle(chip.id)}
		>
			{chip.label} ({counts[chip.id]})
		</button>
	{/each}
</div>

<style>
	.filter-chips {
		display: flex;
		gap: 8px;
	}

	.chip {
		appearance: none;
		background: none;
		border: 1px solid var(--color-separator);
		border-radius: 0;
		padding: 4px 12px;
		font-family: inherit;
		font-size: 12px;
		letter-spacing: 0.03em;
		text-transform: uppercase;
		color: var(--color-text-tertiary);
		cursor: pointer;
		transition: color 0.15s, border-color 0.15s;
	}

	.chip.active {
		border-color: var(--color-text-primary);
		color: var(--color-text-primary);
	}
</style>
