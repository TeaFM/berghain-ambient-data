<script lang="ts">
	let { value, label }: { value: string; label: string } = $props();
</script>

<div class="stat-card">
	<span class="stat-value">{value}</span>
	<span class="stat-label">{label}</span>
</div>

<style>
	.stat-card {
		display: flex;
		flex-direction: column;
		align-items: center;
		padding: 24px;
	}

	.stat-value {
		font-family: 'SF Mono', ui-monospace, monospace;
		font-weight: 300;
		font-size: 36px;
		letter-spacing: 0.02em;
		color: var(--color-text-primary);
		line-height: 1.1;
	}

	.stat-label {
		font-size: 12px;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		color: var(--color-text-tertiary);
		margin-top: 8px;
	}
</style>
