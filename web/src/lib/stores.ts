import { writable } from 'svelte/store';
import type { AppData } from './data';
import type { ViewTab } from './types';

export const appData = writable<AppData | null>(null);
export const activeTab = writable<ViewTab>('timeline');
export const selectedArtistId = writable<number | null>(null);
export const searchQuery = writable<string>('');
