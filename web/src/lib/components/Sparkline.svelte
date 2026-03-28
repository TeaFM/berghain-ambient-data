<script lang="ts">
	let { yearly, highlighted = false }: { yearly: Record<string, number>; highlighted?: boolean } =
		$props();

	const startYear = 2006;
	const endYear = 2026;
	const years = Array.from({ length: endYear - startYear + 1 }, (_, i) =>
		String(startYear + i)
	);

	const maxCount = $derived(Math.max(1, ...years.map((y) => yearly[y] ?? 0)));
	const barWidth = 120 / years.length;
</script>

<svg width="120" height="16" viewBox="0 0 120 16" class="sparkline">
	{#each years as year, i}
		{@const count = yearly[year] ?? 0}
		{#if count > 0}
			{@const h = (count / maxCount) * 16}
			<rect
				x={i * barWidth}
				y={16 - h}
				width={barWidth - 1}
				height={h}
				fill={highlighted ? 'var(--color-accent)' : 'var(--color-text-tertiary)'}
			/>
		{/if}
	{/each}
</svg>

<style>
	.sparkline {
		display: block;
		flex-shrink: 0;
	}
</style>
