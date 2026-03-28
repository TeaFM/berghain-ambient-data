<script lang="ts">
	import type { Event } from '$lib/types';
	import * as d3 from 'd3';

	interface Props {
		events: Event[];
	}

	let { events }: Props = $props();

	let containerWidth = $state(0);
	const height = 60;

	const sortedEvents = $derived(
		[...events].sort((a, b) => a.date.localeCompare(b.date))
	);

	const xScale = $derived.by(() => {
		if (sortedEvents.length === 0 || containerWidth === 0) return null;
		const dates = sortedEvents.map((e) => new Date(e.date));
		return d3
			.scaleTime()
			.domain([d3.min(dates)!, d3.max(dates)!])
			.range([20, containerWidth - 20]);
	});

	const yearTicks = $derived.by(() => {
		if (!xScale) return [];
		const [minDate, maxDate] = xScale.domain();
		const startYear = minDate.getFullYear();
		const endYear = maxDate.getFullYear();
		const ticks: { year: number; x: number }[] = [];
		for (let y = startYear; y <= endYear; y++) {
			// Show every 2nd or 5th year if range is large
			const range = endYear - startYear;
			if (range > 15 && y % 5 !== 0) continue;
			if (range > 8 && range <= 15 && y % 2 !== 0) continue;
			ticks.push({ year: y, x: xScale(new Date(y, 0, 1)) });
		}
		return ticks;
	});

	function eventHeight(type: Event['type']): number {
		if (type === 'klubnacht') return height;
		if (type === 'recurring') return height * 0.6;
		return height * 0.3;
	}
</script>

<div class="timeline-container" bind:clientWidth={containerWidth}>
	{#if containerWidth > 0 && xScale}
		<svg width={containerWidth} {height}>
			{#each sortedEvents as event}
				{@const h = eventHeight(event.type)}
				<rect
					x={xScale(new Date(event.date))}
					y={height - h}
					width={2}
					{h}
					height={h}
					fill="var(--color-timeline-mark)"
					opacity={0.7}
				/>
			{/each}
			{#each yearTicks as tick}
				<text
					x={tick.x}
					y={height - 2}
					text-anchor="middle"
					class="year-label"
				>
					{tick.year}
				</text>
			{/each}
		</svg>
	{/if}
</div>

<style>
	.timeline-container {
		width: 100%;
		height: 60px;
		position: relative;
	}

	svg {
		display: block;
	}

	.year-label {
		font-family: 'SF Mono', ui-monospace, monospace;
		font-size: 9px;
		fill: var(--color-text-tertiary);
		letter-spacing: 0.02em;
	}
</style>
