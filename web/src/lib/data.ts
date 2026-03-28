import type { Event, Artist, Stats } from './types';

export interface AppData {
	events: Event[];
	artists: Artist[];
	stats: Stats;
	coplay: Record<string, [number, number][]>;
	// Lookup maps
	artistById: Map<number, Artist>;
	eventsByArtistId: Map<number, Event[]>;
}

export async function loadData(): Promise<AppData> {
	const [events, artists, stats, coplay] = await Promise.all([
		fetch('/data/events.json').then((r) => r.json()),
		fetch('/data/artists.json').then((r) => r.json()),
		fetch('/data/stats.json').then((r) => r.json()),
		fetch('/data/coplay.json').then((r) => r.json())
	]);

	// Build lookup maps
	const artistById = new Map<number, Artist>();
	for (const a of artists) artistById.set(a.id, a);

	const eventsByArtistId = new Map<number, Event[]>();
	for (const e of events) {
		for (const aid of e.artistIds) {
			if (!eventsByArtistId.has(aid)) eventsByArtistId.set(aid, []);
			eventsByArtistId.get(aid)!.push(e);
		}
	}

	return { events, artists, stats, coplay, artistById, eventsByArtistId };
}
