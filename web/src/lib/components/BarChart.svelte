<script lang="ts">
	import { scaleBand, scaleLinear } from 'd3';

	let {
		data,
		height = 200,
		color = 'var(--color-text-primary)',
		accentIndex
	}: {
		data: Array<{ label: string; value: number }>;
		height?: number;
		color?: string;
		accentIndex?: number;
	} = $props();

	let containerWidth = $state(0);

	const margin = { top: 8, right: 16, bottom: 40, left: 48 };

	const innerWidth = $derived(Math.max(0, containerWidth - margin.left - margin.right));
	const innerHeight = $derived(Math.max(0, height - margin.top - margin.bottom));

	const xScale = $derived(
		scaleBand<string>()
			.domain(data.map((d) => d.label))
			.range([0, innerWidth])
			.padding(0.25)
	);

	const maxValue = $derived(Math.max(1, ...data.map((d) => d.value)));

	const yScale = $derived(scaleLinear().domain([0, maxValue]).nice().range([innerHeight, 0]));

	const yTicks = $derived(yScale.ticks(4));

	let hoveredIndex = $state<number | null>(null);
</script>

<div class="bar-chart" bind:clientWidth={containerWidth}>
	{#if containerWidth > 0}
		<svg width={containerWidth} {height}>
			<g transform="translate({margin.left},{margin.top})">
				<!-- Horizontal grid lines -->
				{#each yTicks as tick}
					<line
						x1={0}
						x2={innerWidth}
						y1={yScale(tick)}
						y2={yScale(tick)}
						stroke="var(--color-separator)"
						stroke-width="0.5"
					/>
				{/each}

				<!-- Bars -->
				{#each data as d, i}
					{@const barX = xScale(d.label) ?? 0}
					{@const barW = xScale.bandwidth()}
					{@const barH = innerHeight - yScale(d.value)}
					{@const isHovered = hoveredIndex === i}
					{@const isAccent = accentIndex === i}
					<rect
						x={barX}
						y={yScale(d.value)}
						width={barW}
						height={barH}
						fill={isHovered || isAccent ? 'var(--color-accent)' : color}
						opacity={isHovered || isAccent ? 1 : 0.85}
						role="img"
						aria-label="{d.label}: {d.value}"
						onmouseenter={() => (hoveredIndex = i)}
						onmouseleave={() => (hoveredIndex = null)}
					/>
				{/each}

				<!-- X-axis labels -->
				{#each data as d}
					{@const x = (xScale(d.label) ?? 0) + xScale.bandwidth() / 2}
					<text
						{x}
						y={innerHeight + 16}
						text-anchor={data.length > 12 ? 'end' : 'middle'}
						transform={data.length > 12
							? `rotate(-45, ${x}, ${innerHeight + 16})`
							: undefined}
						class="axis-label"
					>
						{d.label}
					</text>
				{/each}

				<!-- Y-axis labels -->
				{#each yTicks as tick}
					<text x={-8} y={yScale(tick)} text-anchor="end" dominant-baseline="middle" class="axis-label">
						{tick}
					</text>
				{/each}

				<!-- Tooltip -->
				{#if hoveredIndex !== null}
					{@const d = data[hoveredIndex]}
					{@const tx = (xScale(d.label) ?? 0) + xScale.bandwidth() / 2}
					{@const ty = yScale(d.value) - 8}
					<text x={tx} y={ty} text-anchor="middle" class="tooltip-text">
						{d.value.toLocaleString()}
					</text>
				{/if}
			</g>
		</svg>
	{/if}
</div>

<style>
	.bar-chart {
		width: 100%;
	}

	.axis-label {
		font-family: 'SF Mono', ui-monospace, monospace;
		font-size: 10px;
		fill: var(--color-text-tertiary);
		letter-spacing: 0.02em;
	}

	.tooltip-text {
		font-family: 'SF Mono', ui-monospace, monospace;
		font-size: 11px;
		font-weight: 500;
		fill: var(--color-accent);
		letter-spacing: 0.02em;
	}

	rect {
		transition: fill 0.15s ease, opacity 0.15s ease;
		cursor: default;
	}
</style>
