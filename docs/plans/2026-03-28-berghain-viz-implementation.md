# Berghain Ambient Data — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build an interactive web app to explore every artist who has played at Berghain (2006–2026).

**Architecture:** SvelteKit static site with D3.js visualizations. Python script exports SQLite → JSON. Four views (Timeline, Artists, Events, Stats) plus Artist Detail with co-play network graph. Kraftwerk monochrome design tokens.

**Tech Stack:** SvelteKit 2, D3.js 7, Vite, static adapter, Python 3.12 (data export only)

---

### Task 1: Data Export Script

Export SQLite to static JSON files the web app will consume.

**Files:**
- Create: `berghain/export_json.py`

**Step 1: Write the export script**

```python
"""Export SQLite database to static JSON files for the web app."""

import json
import sqlite3
from pathlib import Path
from collections import defaultdict

DB_PATH = Path(__file__).parent.parent / "berghain.db"
OUT_DIR = Path(__file__).parent.parent / "web" / "static" / "data"


def classify_event(name: str) -> str:
    n = name.lower()
    if "klubnacht" in n:
        return "klubnacht"
    if any(s in n for s in ["finest", "perlonized", "kompaktorama", "säule", "saule"]):
        return "recurring"
    return "oneoff"


def parse_date(date_str: str) -> str:
    """Convert 'Fri, 6 Jan 2006' to '2006-01-06' for sorting."""
    from datetime import datetime
    try:
        dt = datetime.strptime(date_str, "%a, %d %b %Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        return date_str


def export():
    conn = sqlite3.connect(DB_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # --- events.json ---
    events = []
    for row in conn.execute("""
        SELECT e.id, e.ra_url, e.name, e.date, e.attendance,
               GROUP_CONCAT(a.id) as artist_ids
        FROM events e
        LEFT JOIN performances p ON p.event_id = e.id
        LEFT JOIN artists a ON a.id = p.artist_id
        GROUP BY e.id ORDER BY e.date
    """).fetchall():
        iso_date = parse_date(row[3])
        artist_ids = [int(x) for x in row[5].split(",")] if row[5] else []
        events.append({
            "id": row[0],
            "url": row[1],
            "name": row[2],
            "date": iso_date,
            "dateDisplay": row[3],
            "attendance": row[4],
            "type": classify_event(row[2]),
            "artistIds": artist_ids,
        })

    with open(OUT_DIR / "events.json", "w") as f:
        json.dump(events, f, separators=(",", ":"))
    print(f"Exported {len(events)} events")

    # --- artists.json ---
    artists = []
    for row in conn.execute("""
        SELECT a.id, a.name, COUNT(DISTINCT p.event_id) as gigs,
               MIN(e.date) as first_date, MAX(e.date) as last_date
        FROM artists a
        JOIN performances p ON p.artist_id = a.id
        JOIN events e ON e.id = p.event_id
        GROUP BY a.id ORDER BY gigs DESC
    """).fetchall():
        # Compute yearly activity for sparkline
        yearly = conn.execute("""
            SELECT substr(e.date, -4), COUNT(*)
            FROM performances p JOIN events e ON e.id = p.event_id
            WHERE p.artist_id = ? GROUP BY substr(e.date, -4)
        """, (row[0],)).fetchall()
        year_map = {y: c for y, c in yearly if y and y.isdigit()}

        artists.append({
            "id": row[0],
            "name": row[1],
            "gigs": row[2],
            "firstDate": parse_date(row[3]) if row[3] else None,
            "lastDate": parse_date(row[4]) if row[4] else None,
            "yearly": year_map,
        })

    with open(OUT_DIR / "artists.json", "w") as f:
        json.dump(artists, f, separators=(",", ":"))
    print(f"Exported {len(artists)} artists")

    # --- coplay.json ---
    # Top 30 co-play connections per artist
    print("Computing co-play graph (this takes a moment)...")
    coplay = defaultdict(lambda: defaultdict(int))
    for row in conn.execute("""
        SELECT p1.artist_id, p2.artist_id, COUNT(*) as shared
        FROM performances p1
        JOIN performances p2 ON p1.event_id = p2.event_id AND p1.artist_id < p2.artist_id
        GROUP BY p1.artist_id, p2.artist_id
        HAVING shared >= 2
    """).fetchall():
        coplay[row[0]][row[1]] = row[2]
        coplay[row[1]][row[0]] = row[2]

    # Prune to top 30 per artist
    pruned = {}
    for artist_id, connections in coplay.items():
        top = sorted(connections.items(), key=lambda x: -x[1])[:30]
        pruned[str(artist_id)] = [[aid, count] for aid, count in top]

    with open(OUT_DIR / "coplay.json", "w") as f:
        json.dump(pruned, f, separators=(",", ":"))
    print(f"Exported co-play data for {len(pruned)} artists")

    # --- stats.json ---
    stats = {
        "totalEvents": len(events),
        "totalArtists": len(artists),
        "totalPerformances": conn.execute("SELECT COUNT(*) FROM performances").fetchone()[0],
        "eventsPerYear": {},
        "artistsPerYear": {},
        "avgLineupPerYear": {},
    }
    for row in conn.execute("""
        SELECT substr(e.date, -4) as yr, COUNT(DISTINCT e.id), COUNT(DISTINCT p.artist_id),
               ROUND(CAST(COUNT(p.id) AS FLOAT) / COUNT(DISTINCT e.id), 1)
        FROM events e LEFT JOIN performances p ON p.event_id = e.id
        GROUP BY yr HAVING yr GLOB '[0-9]*' ORDER BY yr
    """).fetchall():
        stats["eventsPerYear"][row[0]] = row[1]
        stats["artistsPerYear"][row[0]] = row[2]
        stats["avgLineupPerYear"][row[0]] = row[3]

    with open(OUT_DIR / "stats.json", "w") as f:
        json.dump(stats, f, separators=(",", ":"))
    print("Exported stats")

    conn.close()


if __name__ == "__main__":
    export()
```

**Step 2: Run the export**

Run: `cd ~/Desktop/1.\ Projects/berghain-ambient-data && source .venv/bin/activate && python -m berghain.export_json`

Expected: Creates `web/static/data/{events,artists,coplay,stats}.json`

**Step 3: Commit**

```bash
git add berghain/export_json.py web/static/data/
git commit -m "feat: add JSON export for web app"
```

---

### Task 2: SvelteKit Project Scaffold

**Files:**
- Create: `web/` directory with SvelteKit project

**Step 1: Scaffold SvelteKit**

```bash
cd ~/Desktop/1.\ Projects/berghain-ambient-data
npx sv create web --template minimal --types ts
cd web
npm install
npm install d3 @types/d3
npm install -D @sveltejs/adapter-static
```

**Step 2: Configure static adapter**

Replace `web/svelte.config.js`:

```javascript
import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

export default {
  kit: {
    adapter: adapter({
      pages: 'build',
      assets: 'build',
      fallback: 'index.html',
    }),
  },
  preprocess: vitePreprocess(),
};
```

**Step 3: Verify build**

Run: `cd web && npm run build`
Expected: Builds to `web/build/`

**Step 4: Commit**

```bash
git add web/
git commit -m "feat: scaffold SvelteKit project with static adapter"
```

---

### Task 3: Design Tokens & Global Styles

**Files:**
- Create: `web/src/lib/tokens.ts`
- Create: `web/src/app.css`

**Step 1: Create design tokens**

`web/src/lib/tokens.ts`:

```typescript
export const colors = {
  light: {
    background: '#FAFAFA',
    surface: '#FFFFFF',
    surfaceElevated: '#FFFFFF',
    textPrimary: '#0A0A0A',
    textSecondary: '#5A5A5A',
    textTertiary: '#9A9A9A',
    accent: '#E00000',
    separator: '#E0E0E0',
    timelineTrack: '#D0D0D0',
    timelineMark: '#0A0A0A',
    timelineMarkDim: '#C0C0C0',
    graphNode: '#0A0A0A',
    graphEdgeStrong: '#0A0A0A',
    graphEdgeWeak: '#D0D0D0',
  },
  dark: {
    background: '#0A0A0A',
    surface: '#141414',
    surfaceElevated: '#1C1C1C',
    textPrimary: '#F0F0F0',
    textSecondary: '#808080',
    textTertiary: '#4A4A4A',
    accent: '#FF1A1A',
    separator: '#2A2A2A',
    timelineTrack: '#2A2A2A',
    timelineMark: '#F0F0F0',
    timelineMarkDim: '#333333',
    graphNode: '#F0F0F0',
    graphEdgeStrong: '#F0F0F0',
    graphEdgeWeak: '#2A2A2A',
  },
} as const;
```

**Step 2: Create global CSS**

`web/src/app.css` with CSS custom properties derived from tokens, typography system (SF Pro / system-ui, wide-tracked light titles, SF Mono for numbers), 8pt grid spacing utilities, hairline separators, sharp rectangles, dark mode via `prefers-color-scheme`.

**Step 3: Commit**

```bash
git add web/src/lib/tokens.ts web/src/app.css
git commit -m "feat: add Kraftwerk monochrome design tokens and global styles"
```

---

### Task 4: Data Loading & Store

**Files:**
- Create: `web/src/lib/data.ts`
- Create: `web/src/lib/stores.ts`
- Create: `web/src/lib/types.ts`

**Step 1: Define TypeScript types**

`web/src/lib/types.ts`:

```typescript
export interface Event {
  id: number;
  url: string;
  name: string;
  date: string;        // ISO: 2006-01-06
  dateDisplay: string;  // "Fri, 6 Jan 2006"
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

export interface CoplayEntry {
  artistId: number;
  shared: number;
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
```

**Step 2: Create data loader**

`web/src/lib/data.ts` — fetches all four JSON files, builds lookup maps (artist by ID, events by artist ID), exposes as async init function.

**Step 3: Create Svelte stores**

`web/src/lib/stores.ts` — writable stores for: loaded data, active view, selected artist, search query, active filters.

**Step 4: Commit**

```bash
git add web/src/lib/
git commit -m "feat: add data types, loader, and Svelte stores"
```

---

### Task 5: App Shell & Navigation

**Files:**
- Create: `web/src/routes/+layout.svelte`
- Create: `web/src/routes/+page.svelte`
- Create: `web/src/lib/components/Nav.svelte`

**Step 1: Create navigation component**

`Nav.svelte` — horizontal tab bar with four tabs: Timeline, Artists, Events, Stats. Kraftwerk style: wide-tracked uppercase labels, hairline bottom border, red underline on active tab. Fixed to top.

**Step 2: Create layout**

`+layout.svelte` — loads data on mount, shows loading state, renders Nav + slot. App title "BERGHAIN" in heroTitle style (light weight, ultra-wide tracking) above nav.

**Step 3: Create page with tab switching**

`+page.svelte` — switches between the four view components based on active store. Lazy imports each view.

**Step 4: Verify dev server**

Run: `cd web && npm run dev`
Expected: App loads with nav tabs, switching works.

**Step 5: Commit**

```bash
git add web/src/
git commit -m "feat: add app shell with Kraftwerk-style navigation"
```

---

### Task 6: Artists View

**Files:**
- Create: `web/src/lib/components/ArtistList.svelte`
- Create: `web/src/lib/components/ArtistRow.svelte`
- Create: `web/src/lib/components/Sparkline.svelte`
- Create: `web/src/lib/components/FilterChips.svelte`

**Step 1: Build Sparkline component**

`Sparkline.svelte` — inline SVG, 120px wide × 16px tall. Takes `yearly: Record<string, number>`, renders 2006–2026 as tiny bars. Monochrome, accent color if selected.

**Step 2: Build ArtistRow**

`ArtistRow.svelte` — single row: artist name (cardTitle) · Sparkline · gig count (mono, right-aligned). Click dispatches select event.

**Step 3: Build FilterChips**

`FilterChips.svelte` — horizontal row of toggle chips: Residents (50+), Regulars (10-49), Guests (2-9), One-timers (1). Shows count per tier.

**Step 4: Build ArtistList**

`ArtistList.svelte` — search input at top, filter chips below, virtualized list of ArtistRow components (use `svelte-virtual-list` or simple windowing for 4,357 rows). Sort dropdown: appearances, alphabetical, first/last date.

**Step 5: Wire click → Artist Detail navigation**

Clicking an artist row sets `selectedArtist` store, which triggers the Artist Detail view (Task 8).

**Step 6: Commit**

```bash
git add web/src/lib/components/
git commit -m "feat: add Artists view with search, filters, and sparklines"
```

---

### Task 7: Events View

**Files:**
- Create: `web/src/lib/components/EventList.svelte`
- Create: `web/src/lib/components/EventRow.svelte`
- Create: `web/src/lib/components/ArtistPill.svelte`

**Step 1: Build ArtistPill**

`ArtistPill.svelte` — inline clickable chip showing artist name. Monochrome border, turns red on hover. Click navigates to artist detail.

**Step 2: Build EventRow**

`EventRow.svelte` — date (mono, caption) · event name (cardTitle) · artist count (mono). Expandable: click toggles inline expansion showing full lineup as ArtistPill grid.

**Step 3: Build EventList**

`EventList.svelte` — year dropdown filter, series filter (Klubnacht/Recurring/One-off/All), artist name search. Reverse-chronological virtualized list.

**Step 4: Commit**

```bash
git add web/src/lib/components/
git commit -m "feat: add Events view with filters and expandable lineups"
```

---

### Task 8: Artist Detail View

**Files:**
- Create: `web/src/lib/components/ArtistDetail.svelte`
- Create: `web/src/lib/components/ArtistTimeline.svelte`
- Create: `web/src/lib/components/CoplayGraph.svelte`

**Step 1: Build ArtistTimeline**

`ArtistTimeline.svelte` — horizontal SVG strip, same mark language as main timeline but only this artist's events. D3 time scale, 2006–2026 axis.

**Step 2: Build CoplayGraph**

`CoplayGraph.svelte` — D3 force-directed graph in an SVG. Center node = selected artist (large, labeled). Connected nodes sized by their total gigs, edges weighted by co-play count. Force simulation: charge repulsion, link distance inversely proportional to edge weight. Click a node → update selectedArtist store (infinite drill-down). Tooltip on hover showing name + shared count.

Key D3 setup:
- `d3.forceSimulation()` with `forceLink`, `forceManyBody`, `forceCenter`
- Nodes: circles with radius = `Math.sqrt(gigs) * 1.5`
- Edges: lines with stroke-width = `Math.sqrt(shared)`
- Center node gets the red accent color
- Labels on nodes with gigs > 20

**Step 3: Build ArtistDetail**

`ArtistDetail.svelte` — composes header card (name, gigs, date range, tier badge), ArtistTimeline, and CoplayGraph. Back button to return to Artists list. Full-width layout.

**Step 4: Commit**

```bash
git add web/src/lib/components/
git commit -m "feat: add Artist Detail with personal timeline and co-play network"
```

---

### Task 9: Timeline View (Hero)

**Files:**
- Create: `web/src/lib/components/Timeline.svelte`
- Create: `web/src/lib/components/TimelineCanvas.svelte`
- Create: `web/src/lib/components/EventPopover.svelte`

**Step 1: Build TimelineCanvas**

`TimelineCanvas.svelte` — the core D3 visualization. SVG with horizontal scroll.

D3 setup:
- `d3.scaleTime()` domain 2006-01-01 → 2026-12-31
- Year labels along top axis (sectionTitle style)
- Month gridlines (hairline)
- Event marks as rectangles: height varies by type (klubnacht=100%, recurring=60%, oneoff=30%)
- Cancelled events: dashed stroke, no fill
- Zoom: `d3.zoom()` with x-only transform, clamped to data range
- Artist overlay mode: when `selectedArtist` store is set, matching events turn red, others dim

**Step 2: Build EventPopover**

`EventPopover.svelte` — positioned popover that appears on event click. Shows: event name, date, full lineup as ArtistPill components, RA link. Positioned near the clicked mark.

**Step 3: Build Timeline wrapper**

`Timeline.svelte` — search bar at top (for artist overlay), TimelineCanvas below. Search sets a highlighted artist, their events glow red on the timeline.

**Step 4: Commit**

```bash
git add web/src/lib/components/
git commit -m "feat: add Timeline view with zoom, event marks, and artist overlay"
```

---

### Task 10: Stats View

**Files:**
- Create: `web/src/lib/components/StatsView.svelte`
- Create: `web/src/lib/components/BarChart.svelte`
- Create: `web/src/lib/components/StatCard.svelte`

**Step 1: Build BarChart**

`BarChart.svelte` — reusable D3 bar chart. Props: data (array of {label, value}), width, height, color. Monochrome with hairline axis. Labels in caption mono style. Hover shows value.

**Step 2: Build StatCard**

`StatCard.svelte` — large number (heroTitle, mono) with label below (caption). E.g. "4,357" / "unique artists".

**Step 3: Build StatsView**

`StatsView.svelte` — grid layout:
- Row 1: Four StatCards (events, artists, performances, avg lineup size)
- Row 2: Events per year bar chart (full width)
- Row 3: Unique artists per year bar chart (full width)
- Row 4: Top 20 residents horizontal bar chart
- Row 5: Artist distribution (pie/donut or just stat cards for tiers)

**Step 4: Commit**

```bash
git add web/src/lib/components/
git commit -m "feat: add Stats view with charts and stat cards"
```

---

### Task 11: Dark Mode & Polish

**Files:**
- Modify: `web/src/app.css`
- Modify: All components for dark mode token usage

**Step 1: Wire CSS custom properties to prefers-color-scheme**

Ensure all components use `var(--color-*)` tokens. Add dark mode media query that swaps all tokens.

**Step 2: Add transitions**

Subtle fade transitions on view switches (150ms). Popover entrance animation (scale from 0.95, opacity from 0).

**Step 3: Responsive layout**

- Desktop (>1024px): full-width timeline, side-by-side panels where appropriate
- Tablet (768-1024px): stacked layout, smaller timeline
- Mobile (<768px): stacked, simplified timeline (less zoom), full-width lists

**Step 4: Commit**

```bash
git add web/
git commit -m "feat: add dark mode, transitions, and responsive layout"
```

---

### Task 12: Deploy Setup

**Files:**
- Modify: `web/package.json`
- Create: `web/static/favicon.ico` (optional, simple geometric mark)

**Step 1: Add preview and build scripts**

Ensure `npm run build` produces a deployable `web/build/` directory.

**Step 2: Test production build**

```bash
cd web && npm run build && npx serve build
```

Expected: Full app works from static files.

**Step 3: Commit and tag**

```bash
git add .
git commit -m "feat: production build and deploy config"
git tag v0.1.0
```

---

## Task Dependency Graph

```
Task 1 (JSON export) ──┐
                       ├── Task 4 (Data/Stores) ── Task 5 (Shell/Nav) ──┐
Task 2 (SvelteKit)  ───┤                                                ├── Task 6 (Artists)
Task 3 (Tokens/CSS) ───┘                                                ├── Task 7 (Events)
                                                                        ├── Task 8 (Artist Detail)
                                                                        ├── Task 9 (Timeline)
                                                                        ├── Task 10 (Stats)
                                                                        ├── Task 11 (Polish)
                                                                        └── Task 12 (Deploy)
```

Tasks 1-3 can run in parallel. Tasks 6-10 can run in parallel after Task 5. Tasks 6-10 each depend on Task 4 (data) and Task 5 (shell).
