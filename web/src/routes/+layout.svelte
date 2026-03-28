<script lang="ts">
	import '../app.css';
	import favicon from '$lib/assets/favicon.svg';
	import Nav from '$lib/components/Nav.svelte';
	import { appData } from '$lib/stores';
	import { loadData } from '$lib/data';
	import { onMount } from 'svelte';

	let { children } = $props();

	onMount(async () => {
		const data = await loadData();
		$appData = data;
	});
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

<div class="app">
	{#if $appData}
		<header class="header">
			<h1 class="hero-title">BERGHAIN</h1>
			<Nav />
		</header>
		<main class="main">
			{@render children()}
		</main>
	{:else}
		<div class="loading">
			<h1 class="hero-title">BERGHAIN</h1>
		</div>
	{/if}
</div>

<style>
	.app {
		min-height: 100vh;
	}

	.header {
		position: sticky;
		top: 0;
		background: var(--color-background);
		z-index: 10;
		padding: 24px 24px 0;
		text-align: center;
	}

	.main {
		padding: 24px;
	}

	.loading {
		display: flex;
		align-items: center;
		justify-content: center;
		min-height: 100vh;
		animation: pulse 2s ease-in-out infinite;
	}

	@keyframes pulse {
		0%,
		100% {
			opacity: 0.4;
		}
		50% {
			opacity: 1;
		}
	}
</style>
