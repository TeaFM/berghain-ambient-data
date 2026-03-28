<script lang="ts">
	import type { Event } from '$lib/types';
	import * as d3 from 'd3';
	import { onMount } from 'svelte';

	interface Props {
		events: Event[];
		highlightedArtistId: number | null;
		onEventClick: (event: Event, x: number, y: number) => void;
	}

	let { events, highlightedArtistId, onEventClick }: Props = $props();

	let svgEl: SVGSVGElement;
	let width = $state(800);

	const height = 400;
	const margin = { top: 40, right: 20, bottom: 30, left: 20 };

	const plotTop = margin.top;
	const plotBottom = height - margin.bottom;
	const plotHeight = plotBottom - plotTop;

	const domainStart = new Date(2006, 0, 1);
	const domainEnd = new Date(2026, 11, 31);

	// Parse event dates once
	const parsedDates = $derived(
		events.map((e) => new Date(e.date))
	);

	// Build artist-to-event index for highlight lookups
	const highlightedEventIds = $derived.by(() => {
		if (highlightedArtistId === null) return null;
		const set = new Set<number>();
		for (const e of events) {
			if (e.artistIds.includes(highlightedArtistId)) {
				set.add(e.id);
			}
		}
		return set;
	});

	let currentTransform = $state(d3.zoomIdentity);

	const xScale = $derived(
		d3.scaleTime()
			.domain([domainStart, domainEnd])
			.range([margin.left, width - margin.right])
	);

	const zoomedX = $derived(currentTransform.rescaleX(xScale));

	// Year ticks
	const yearTicks = $derived(
		d3.timeYear.range(domainStart, new Date(2027, 0, 1))
	);

	// Month ticks (shown when zoomed)
	const monthTicks = $derived(
		d3.timeMonth.range(domainStart, domainEnd)
	);

	const showMonths = $derived(currentTransform.k > 2);

	onMount(() => {
		const svg = d3.select(svgEl);

		const zoom = d3.zoom<SVGSVGElement, unknown>()
			.scaleExtent([1, 50])
			.translateExtent([[margin.left, 0], [width - margin.right, height]])
			.extent([[margin.left, 0], [width - margin.right, height]])
			.on('zoom', (event) => {
				currentTransform = event.transform;
			});

		svg.call(zoom);

		// Update zoom extent when width changes
		$effect(() => {
			zoom
				.translateExtent([[margin.left, 0], [width - margin.right, height]])
				.extent([[margin.left, 0], [width - margin.right, height]]);
		});
	});

	function markY(type: Event['type']): number {
		switch (type) {
			case 'klubnacht': return plotTop;
			case 'recurring': return plotTop + plotHeight * 0.2;
			case 'oneoff': return plotTop + plotHeight * 0.35;
		}
	}

	function markHeight(type: Event['type']): number {
		switch (type) {
			case 'klubnacht': return plotHeight;
			case 'recurring': return plotHeight * 0.6;
			case 'oneoff': return plotHeight * 0.3;
		}
	}

	function markWidth(): number {
		if (currentTransform.k > 10) return 3;
		if (currentTransform.k > 3) return 2;
		return 1;
	}

	function markOpacity(): number {
		if (currentTransform.k > 3) return 0.9;
		return 0.6;
	}

	function isCancelled(name: string): boolean {
		return name.includes('[Cancelled]');
	}

	function fillForEvent(event: Event): string {
		if (highlightedEventIds === null) return 'var(--color-timeline-mark)';
		return highlightedEventIds.has(event.id)
			? 'var(--color-accent)'
			: 'var(--color-timeline-mark-dim)';
	}

	function handleEventClick(event: Event, mouseEvent: MouseEvent) {
		onEventClick(event, mouseEvent.clientX, mouseEvent.clientY);
	}
</script>

<div class="timeline-canvas" bind:clientWidth={width}>
	<svg bind:this={svgEl} {width} {height}>
		<!-- Clip path for plot area -->
		<defs>
			<clipPath id="plot-clip">
				<rect x={margin.left} y={0} width={width - margin.left - margin.right} {height} />
			</clipPath>
		</defs>

		<g clip-path="url(#plot-clip)">
			<!-- Month gridlines -->
			{#if showMonths}
				{#each monthTicks as month}
					<line
						x1={zoomedX(month)}
						x2={zoomedX(month)}
						y1={plotTop}
						y2={plotBottom}
						stroke="var(--color-separator)"
						stroke-width="0.5"
						opacity="0.3"
					/>
				{/each}
			{/if}

			<!-- Event marks -->
			{#each events as event, i (event.id)}
				{@const cx = zoomedX(parsedDates[i])}
				{@const cancelled = isCancelled(event.name)}
				{#if cx >= margin.left - 10 && cx <= width - margin.right + 10}
					{#if cancelled}
						<!-- svelte-ignore a11y_click_events_have_key_events -->
						<rect
							x={cx}
							y={markY(event.type)}
							width={markWidth()}
							height={markHeight(event.type)}
							fill="none"
							stroke={fillForEvent(event)}
							stroke-width="1"
							stroke-dasharray="2,2"
							class="event-mark"
							role="button"
							tabindex="-1"
							onclick={(e) => handleEventClick(event, e)}
						/>
					{:else}
						<!-- svelte-ignore a11y_click_events_have_key_events -->
						<rect
							x={cx}
							y={markY(event.type)}
							width={markWidth()}
							height={markHeight(event.type)}
							fill={fillForEvent(event)}
							opacity={markOpacity()}
							class="event-mark"
							role="button"
							tabindex="-1"
							onclick={(e) => handleEventClick(event, e)}
						/>
					{/if}
				{/if}
			{/each}

			<!-- Year labels -->
			{#each yearTicks as year}
				<text
					x={zoomedX(year)}
					y={margin.top - 12}
					class="year-label"
					text-anchor="middle"
				>{year.getFullYear()}</text>
			{/each}
		</g>
	</svg>
</div>

<style>
	.timeline-canvas {
		width: 100%;
		overflow: hidden;
		cursor: grab;
	}

	.timeline-canvas:active {
		cursor: grabbing;
	}

	svg {
		display: block;
	}

	.event-mark {
		cursor: pointer;
	}

	.event-mark:hover {
		opacity: 0.7;
	}

	.year-label {
		font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', system-ui, sans-serif;
		font-weight: 400;
		font-size: 14px;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		fill: var(--color-text-secondary);
		user-select: none;
		pointer-events: none;
	}
</style>
