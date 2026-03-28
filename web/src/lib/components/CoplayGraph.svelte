<script lang="ts">
	import type { Artist } from '$lib/types';
	import * as d3 from 'd3';

	interface Props {
		artistId: number;
		coplayData: Record<string, [number, number][]>;
		artistById: Map<number, Artist>;
		onArtistClick: (id: number) => void;
	}

	let { artistId, coplayData, artistById, onArtistClick }: Props = $props();

	let containerWidth = $state(0);
	let svgEl: SVGSVGElement | undefined = $state();
	const height = 500;

	let tooltip = $state<{ x: number; y: number; text: string } | null>(null);

	interface GraphNode extends d3.SimulationNodeDatum {
		id: number;
		name: string;
		gigs: number;
		radius: number;
		isCenter: boolean;
	}

	interface GraphLink extends d3.SimulationLinkDatum<GraphNode> {
		weight: number;
	}

	$effect(() => {
		if (!svgEl || containerWidth === 0) return;

		const connections = coplayData[String(artistId)] ?? [];
		const centerArtist = artistById.get(artistId);
		if (!centerArtist) return;

		// Build nodes
		const nodeMap = new Map<number, GraphNode>();
		nodeMap.set(artistId, {
			id: artistId,
			name: centerArtist.name,
			gigs: centerArtist.gigs,
			radius: Math.max(8, Math.sqrt(centerArtist.gigs) * 2),
			isCenter: true
		});

		for (const [otherId, shared] of connections) {
			const other = artistById.get(otherId);
			if (!other) continue;
			nodeMap.set(otherId, {
				id: otherId,
				name: other.name,
				gigs: other.gigs,
				radius: Math.max(4, Math.sqrt(other.gigs) * 1.5),
				isCenter: false
			});
		}

		const nodes = Array.from(nodeMap.values());
		const links: GraphLink[] = connections
			.filter(([otherId]) => nodeMap.has(otherId))
			.map(([otherId, shared]) => ({
				source: artistId,
				target: otherId,
				weight: shared
			}));

		const maxWeight = Math.max(1, ...links.map((l) => l.weight));

		// Clear previous
		const svg = d3.select(svgEl);
		svg.selectAll('*').remove();

		const g = svg.append('g');

		// Links
		const link = g
			.append('g')
			.selectAll('line')
			.data(links)
			.join('line')
			.attr('stroke-width', (d) => Math.max(0.5, Math.sqrt(d.weight) * 0.8))
			.attr('stroke', (d) => {
				const t = d.weight / maxWeight;
				return d3.interpolate(
					getComputedStyle(svgEl!).getPropertyValue('--color-graph-edge-weak').trim() || '#D0D0D0',
					getComputedStyle(svgEl!).getPropertyValue('--color-graph-edge-strong').trim() || '#0A0A0A'
				)(t);
			})
			.attr('stroke-opacity', 0.6);

		// Nodes
		const node = g
			.append('g')
			.selectAll('circle')
			.data(nodes)
			.join('circle')
			.attr('r', (d) => d.radius)
			.attr('fill', (d) =>
				d.isCenter
					? getComputedStyle(svgEl!).getPropertyValue('--color-accent').trim() || '#E00000'
					: getComputedStyle(svgEl!).getPropertyValue('--color-graph-node').trim() || '#0A0A0A'
			)
			.attr('cursor', 'pointer')
			.attr('stroke', 'var(--color-background)')
			.attr('stroke-width', 1.5)
			.on('click', (_event: MouseEvent, d: GraphNode) => {
				if (!d.isCenter) onArtistClick(d.id);
			})
			.on('mouseenter', (event: MouseEvent, d: GraphNode) => {
				const conn = connections.find(([id]) => id === d.id);
				const shared = d.isCenter ? connections.length : (conn ? conn[1] : 0);
				const label = d.isCenter
					? `${d.name} · ${connections.length} connections`
					: `${d.name} · ${shared} shared events`;
				tooltip = { x: event.offsetX, y: event.offsetY - 12, text: label };
			})
			.on('mouseleave', () => {
				tooltip = null;
			});

		// Labels for notable artists
		const labels = g
			.append('g')
			.selectAll('text')
			.data(nodes.filter((d) => d.isCenter || d.gigs > 20 || links.some((l) => {
				const src = typeof l.source === 'object' ? (l.source as GraphNode).id : l.source;
				const tgt = typeof l.target === 'object' ? (l.target as GraphNode).id : l.target;
				return (src === d.id || tgt === d.id) && l.weight > 10;
			})))
			.join('text')
			.text((d) => d.name)
			.attr('font-size', (d) => d.isCenter ? '12px' : '10px')
			.attr('font-family', 'system-ui, sans-serif')
			.attr('fill', 'var(--color-text-secondary)')
			.attr('text-anchor', 'middle')
			.attr('dy', (d) => -d.radius - 4)
			.attr('pointer-events', 'none');

		// Simulation
		const simulation = d3
			.forceSimulation<GraphNode>(nodes)
			.force(
				'link',
				d3
					.forceLink<GraphNode, GraphLink>(links)
					.id((d) => d.id)
					.distance((d) => 150 / Math.sqrt(d.weight))
			)
			.force('charge', d3.forceManyBody().strength(-200))
			.force('center', d3.forceCenter(containerWidth / 2, height / 2))
			.force('collision', d3.forceCollide<GraphNode>().radius((d) => d.radius + 5));

		simulation.on('tick', () => {
			link
				.attr('x1', (d) => (d.source as GraphNode).x!)
				.attr('y1', (d) => (d.source as GraphNode).y!)
				.attr('x2', (d) => (d.target as GraphNode).x!)
				.attr('y2', (d) => (d.target as GraphNode).y!);

			node.attr('cx', (d) => d.x!).attr('cy', (d) => d.y!);

			labels.attr('x', (d) => d.x!).attr('y', (d) => d.y!);
		});

		// Drag behavior
		const drag = d3
			.drag<SVGCircleElement, GraphNode>()
			.on('start', (event, d) => {
				if (!event.active) simulation.alphaTarget(0.3).restart();
				d.fx = d.x;
				d.fy = d.y;
			})
			.on('drag', (event, d) => {
				d.fx = event.x;
				d.fy = event.y;
			})
			.on('end', (event, d) => {
				if (!event.active) simulation.alphaTarget(0);
				d.fx = null;
				d.fy = null;
			});

		node.call(drag);

		return () => {
			simulation.stop();
		};
	});
</script>

<div class="graph-container" bind:clientWidth={containerWidth}>
	<svg bind:this={svgEl} width={containerWidth} {height}></svg>
	{#if tooltip}
		<div
			class="tooltip"
			style="left: {tooltip.x}px; top: {tooltip.y}px"
		>
			{tooltip.text}
		</div>
	{/if}
</div>

<style>
	.graph-container {
		width: 100%;
		position: relative;
		overflow: hidden;
	}

	svg {
		display: block;
	}

	.tooltip {
		position: absolute;
		background: var(--color-surface-elevated);
		color: var(--color-text-primary);
		border: 0.5px solid var(--color-separator);
		padding: 4px 8px;
		font-size: 11px;
		font-family: 'SF Mono', ui-monospace, monospace;
		letter-spacing: 0.02em;
		pointer-events: none;
		white-space: nowrap;
		transform: translate(-50%, -100%);
		z-index: 10;
	}
</style>
