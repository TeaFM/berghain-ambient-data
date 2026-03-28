export interface Event {
	id: number;
	url: string;
	name: string;
	date: string; // ISO: "2006-01-06"
	dateDisplay: string; // "Fri, 6 Jan 2006"
	attendance: number | null;
	type: 'klubnacht' | 'recurring' | 'oneoff';
	artistIds: number[];
}

export interface Artist {
	id: number;
	name: string;
	gigs: number;
	firstDate: string | null;
	lastDate: string | null;
	yearly: Record<string, number>;
}

export interface Stats {
	totalEvents: number;
	totalArtists: number;
	totalPerformances: number;
	eventsPerYear: Record<string, number>;
	artistsPerYear: Record<string, number>;
	avgLineupPerYear: Record<string, number>;
}

export type ArtistTier = 'resident' | 'regular' | 'guest' | 'onetimer';

export function getTier(gigs: number): ArtistTier {
	if (gigs >= 50) return 'resident';
	if (gigs >= 10) return 'regular';
	if (gigs >= 2) return 'guest';
	return 'onetimer';
}

export type ViewTab = 'timeline' | 'artists' | 'events' | 'stats';
