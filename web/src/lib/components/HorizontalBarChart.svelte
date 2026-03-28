<script lang="ts">
	import { scaleLinear } from 'd3';

	let {
		data,
		height,
		color = 'var(--color-text-primary)'
	}: {
		data: Array<{ label: string; value: number }>;
		height?: number;
		color?: string;
	} = $props();

	let containerWidth = $state(0);

	const barHeight = 22;
	const barGap = 4;
	const labelWidth = 160;
	const valueWidth = 48;
	const computedHeight = $derived(height ?? data.length * (barHeight + barGap));

	const maxValue = $derived(Math.max(1, ...data.map((d) => d.value)));

	const barAreaWidth = $derived(Math.max(0, containerWidth - labelWidth - valueWidth - 16));

	const xScale = $derived(scaleLinear().domain([0, maxValue]).range([0, barAreaWidth]));

	let hoveredIndex = $state<number | null>(null);
</script>

<div class="h-bar-chart" bind:clientWidth={containerWidth}>
	{#if containerWidth > 0}
		<svg width={containerWidth} height={computedHeight}>
			{#each data as d, i}
				{@const y = i * (barHeight + barGap)}
				{@const barW = xScale(d.value)}
				{@const isHovered = hoveredIndex === i}

				<!-- Artist name label -->
				<text
					x={labelWidth - 8}
					y={y + barHeight / 2}
					text-anchor="end"
					dominant-baseline="middle"
					class="bar-label"
				>
					{d.label.length > 20 ? d.label.slice(0, 18) + '...' : d.label}
				</text>

				<!-- Bar -->
				<rect
					x={labelWidth}
					{y}
					width={barW}
					height={barHeight}
					fill={isHovered ? 'var(--color-accent)' : color}
					opacity={isHovered ? 1 : 0.85}
					role="img"
					aria-label="{d.label}: {d.value}"
					onmouseenter={() => (hoveredIndex = i)}
					onmouseleave={() => (hoveredIndex = null)}
				/>

				<!-- Value label at end of bar -->
				<text
					x={labelWidth + barW + 6}
					y={y + barHeight / 2}
					dominant-baseline="middle"
					class="value-label"
					fill={isHovered ? 'var(--color-accent)' : 'var(--color-text-tertiary)'}
				>
					{d.value}
				</text>
			{/each}
		</svg>
	{/if}
</div>

<style>
	.h-bar-chart {
		width: 100%;
	}

	.bar-label {
		font-family: 'SF Mono', ui-monospace, monospace;
		font-size: 11px;
		fill: var(--color-text-secondary);
		letter-spacing: 0.02em;
	}

	.value-label {
		font-family: 'SF Mono', ui-monospace, monospace;
		font-size: 11px;
		letter-spacing: 0.02em;
	}

	rect {
		transition: fill 0.15s ease, opacity 0.15s ease;
		cursor: default;
	}
</style>
