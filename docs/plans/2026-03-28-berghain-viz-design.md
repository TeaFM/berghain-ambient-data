# Berghain Ambient Data — Visualization Design

**Date:** 2026-03-28
**Status:** Approved

## Overview

Interactive web app to explore every artist that has played at Berghain (2006–2026). Four views: Timeline, Artists, Events, Stats. Kraftwerk-inspired monochrome aesthetic.

**Dataset:** 4,357 artists · 2,665 events · 21,354 performances

## Tech Stack

- **SvelteKit** — static site generation, minimal bundle
- **D3.js** — timeline canvas, force-directed network graph
- **Static JSON** — entire dataset bundled (~1.5MB, ~300KB gzipped)
- **Deploy:** Vercel / Netlify / GitHub Pages via static adapter

## Design Tokens

### Colors

Pure monochrome. One red accent used only for selection/interaction.

| Token | Light | Dark |
|-------|-------|------|
| background | #FAFAFA | #0A0A0A |
| surface | #FFFFFF | #141414 |
| surfaceElevated | #FFFFFF | #1C1C1C |
| textPrimary | #0A0A0A | #F0F0F0 |
| textSecondary | #5A5A5A | #808080 |
| textTertiary | #9A9A9A | #4A4A4A |
| accent (red) | #E00000 | #FF1A1A |
| separator | #E0E0E0 | #2A2A2A |
| timelineTrack | #D0D0D0 | #2A2A2A |
| timelineMark | #0A0A0A | #F0F0F0 |
| timelineMarkDim | #C0C0C0 | #333333 |
| graphNode | #0A0A0A | #F0F0F0 |
| graphEdgeStrong | #0A0A0A | #F0F0F0 |
| graphEdgeWeak | #D0D0D0 | #2A2A2A |

### Typography

All SF Pro / system font. Light weights, wide tracking on titles.

| Style | Weight | Size | Tracking | Usage |
|-------|--------|------|----------|-------|
| heroTitle | Light | 48px | 0.08em | App title |
| sectionTitle | Regular | 20px | 0.04em | Tab headers, year labels |
| cardTitle | Medium | 17px | 0.01em | Event/artist names |
| body | Regular | 15px | 0 | Lineup lists |
| caption | Regular | 12px | 0.03em | Dates, metadata |
| mono | SF Mono Light | 13px | 0.02em | Counts, stats, numbers |

### Layout

- 8pt spacing grid
- Hairline separators (0.5px)
- Sharp rectangles (0 or 2px radius max)
- No shadows — elevation via background color only
- Generous whitespace

## Views

### 1. Timeline (Hero View)

Horizontal scrollable canvas, 2006→2026.

**Zoom levels:**
- Decade — years as density blocks
- Year — months visible, events as vertical ticks
- Month — events spaced, names visible

**Event marks (geometry, not color):**
- Klubnacht: tall thin rectangle (100% height)
- Recurring series: medium rectangle (60%)
- One-offs: short rectangle (30%)
- Cancelled: dashed outline

**Artist overlay:** Search/select an artist → their events turn red, everything else dims.

**Interaction:** Tap event mark → popover with name, date, full lineup (artists tappable).

### 2. Artists

Searchable ranked list of all 4,357 artists.

**Row:** Name · sparkline heatmap strip (2006–2026) · appearance count (mono)

**Sort:** Appearances (default), alphabetical, first/last appearance date.

**Filter chips:** Residents (50+), Regulars (10-49), Guests (2-9), One-timers (1).

**Tap → Artist Detail.**

### 3. Artist Detail

Full-screen view with three sections:

**Header card:** Name (large) · "198 appearances · 2006–2026" · tier badge

**Personal timeline:** Horizontal strip of their appearances. Same visual language as main timeline but scoped.

**Co-play network graph (D3 force-directed):**
- Center node = this artist
- Connected nodes = artists who shared lineups
- Edge thickness = co-play frequency
- Node size = total Berghain appearances
- Tap connected node → navigate to their detail

### 4. Events

Reverse-chronological list, filterable.

**Row:** Date (mono) · Event name · Artist count (mono)

**Filters:** Year dropdown · Series filter · Artist search

**Expand inline:** Full lineup as tappable artist pills.

### 5. Stats

Static Kraftwerk-clean charts:

1. Events per year (bar) — COVID dip as visual story
2. Unique artists per year (line/bar)
3. Top 20 residents (horizontal bar)
4. Artist distribution stat cards
5. Lineup size over time (avg artists/event by year)

## Data Pipeline

1. SQLite database (from scraper) → Python export script → static JSON files
2. JSON structure:
   - `events.json` — all events with artist ID arrays
   - `artists.json` — all artists with stats pre-computed
   - `coplay.json` — pre-computed co-play adjacency (top N per artist)

Pre-computing co-play data avoids expensive graph calculations at runtime.

## Future: iOS Companion

Phase 2. Location-aware ("you're near Berghain"), push for tonight's lineup, native feel. Shared data layer with web.
