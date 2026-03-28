"""Scrape every artist that has played at Berghain from Resident Advisor.

Uses Playwright with a persistent browser context to avoid anti-bot detection.
"""

import asyncio
import sys
from datetime import datetime
from pathlib import Path

from playwright.async_api import async_playwright, Page

from berghain.db import init_db, get_connection, upsert_event, upsert_artist, link_performance

BASE_URL = "https://ra.co/clubs/5031/past-events"
FIRST_YEAR = 2006
CURRENT_YEAR = datetime.now().year
USER_DATA_DIR = Path(__file__).parent.parent / ".browser-data"


async def dismiss_cookies(page: Page):
    """Dismiss cookie banner if present."""
    try:
        btn = page.get_by_role("button", name="Decline all")
        if await btn.is_visible(timeout=5000):
            await btn.click()
            await page.wait_for_timeout(1000)
    except Exception:
        pass


async def load_all_events(page: Page):
    """Click 'Load more' until all events are loaded."""
    attempts = 0
    while attempts < 100:
        try:
            btn = page.get_by_role("button", name="Load more")
            if not await btn.is_visible(timeout=2000):
                break
            await btn.scroll_into_view_if_needed()
            await btn.click()
            await page.wait_for_timeout(1500)
            attempts += 1
        except Exception:
            break
    if attempts > 0:
        print(f"(loaded {attempts + 1} pages) ", end="", flush=True)


async def extract_events(page: Page) -> list[dict]:
    """Extract event data from the current page using JS evaluation."""
    events = await page.evaluate("""
        () => {
            const cards = document.querySelectorAll('[data-testid="event-listing-card"]');
            const events = [];
            for (const card of cards) {
                const grid = card.querySelector('ul');
                if (!grid) continue;
                const cols = grid.querySelectorAll(':scope > li');
                if (cols.length < 2) continue;

                const infoCol = cols[1];
                const children = Array.from(infoCol.children).filter(c => c.tagName === 'DIV');
                if (children.length < 2) continue;

                const headerDiv = children[0];
                const h3 = headerDiv.querySelector('h3');
                const eventName = h3?.textContent?.trim() || '';
                const linkEl = h3?.querySelector('a');
                const eventUrl = linkEl?.href || '';
                // Date is a sibling div next to the h3, inside the first child wrapper
                // Structure: headerDiv > wrapperDiv > [dateDiv, h3]
                let dateText = '';
                const wrapperDiv = headerDiv.querySelector(':scope > div');
                if (wrapperDiv) {
                    // The date div is a direct child that is NOT an h3 and doesn't contain one
                    for (const child of wrapperDiv.children) {
                        if (child.tagName !== 'H3' && !child.querySelector('h3')) {
                            dateText = child.textContent.trim();
                            break;
                        }
                    }
                }

                const artistText = children[1]?.textContent?.trim() || '';

                let attendance = null;
                if (children.length > 2) {
                    for (const div of children[2].querySelectorAll('div')) {
                        const t = div.textContent.trim().replace(/"/g, '');
                        if (/^\\d+$/.test(t)) {
                            attendance = parseInt(t, 10);
                            break;
                        }
                    }
                }

                if (eventName && eventUrl) {
                    events.push({ date: dateText, name: eventName, url: eventUrl, artists: artistText, attendance });
                }
            }
            return events;
        }
    """)
    return events


async def scrape_year(page: Page, year: int) -> list[dict]:
    """Scrape all events for a given year."""
    url = f"{BASE_URL}?year={year}"
    print(f"  {year}... ", end="", flush=True)

    await page.goto(url, wait_until="networkidle", timeout=60000)
    await dismiss_cookies(page)

    # Wait for event cards to appear
    try:
        await page.wait_for_selector('[data-testid="event-listing-card"]', timeout=15000)
    except Exception:
        print("no events found")
        return []

    # Load all paginated events
    await load_all_events(page)

    events = await extract_events(page)
    print(f"{len(events)} events")

    # Polite delay between years
    await page.wait_for_timeout(2000)
    return events


def store_events(events: list[dict]):
    """Store scraped events in the database."""
    conn = get_connection()
    for ev in events:
        event_id = upsert_event(conn, ev["url"], ev["name"], ev["date"], ev["attendance"])
        if ev["artists"]:
            for name in [a.strip() for a in ev["artists"].split(",") if a.strip()]:
                artist_id = upsert_artist(conn, name)
                link_performance(conn, event_id, artist_id)
    conn.commit()
    conn.close()


def export_csv():
    """Export unique artists and events to CSV."""
    import csv
    from berghain.db import DB_PATH

    conn = get_connection()

    rows = conn.execute("""
        SELECT a.name, COUNT(DISTINCT p.event_id) as event_count,
               MIN(e.date) as first_appearance, MAX(e.date) as last_appearance
        FROM artists a
        JOIN performances p ON p.artist_id = a.id
        JOIN events e ON e.id = p.event_id
        GROUP BY a.id ORDER BY event_count DESC
    """).fetchall()

    csv_path = DB_PATH.parent / "berghain_artists.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["artist", "event_count", "first_appearance", "last_appearance"])
        w.writerows(rows)
    print(f"\nExported {len(rows)} unique artists to {csv_path}")

    event_rows = conn.execute("""
        SELECT e.date, e.name, e.ra_url, e.attendance,
               GROUP_CONCAT(a.name, ', ') as artists
        FROM events e
        LEFT JOIN performances p ON p.event_id = e.id
        LEFT JOIN artists a ON a.id = p.artist_id
        GROUP BY e.id ORDER BY e.date DESC
    """).fetchall()

    events_csv = DB_PATH.parent / "berghain_events.csv"
    with open(events_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "event_name", "ra_url", "attendance", "artists"])
        w.writerows(event_rows)
    print(f"Exported {len(event_rows)} events to {events_csv}")
    conn.close()


async def run(start_year: int = FIRST_YEAR, end_year: int = CURRENT_YEAR):
    init_db()
    print(f"Scraping Berghain events from {start_year} to {end_year}...")
    print(f"Source: {BASE_URL}\n")

    async with async_playwright() as p:
        # Persistent context looks like a real user to anti-bot systems
        USER_DATA_DIR.mkdir(parents=True, exist_ok=True)
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(USER_DATA_DIR),
            headless=False,
            channel="chrome",  # use real Chrome, not Chromium
            args=["--disable-blink-features=AutomationControlled"],
            viewport={"width": 1280, "height": 800},
        )
        page = context.pages[0] if context.pages else await context.new_page()

        for year in range(start_year, end_year + 1):
            events = await scrape_year(page, year)
            if events:
                store_events(events)

        await context.close()

    conn = get_connection()
    total_events = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    total_artists = conn.execute("SELECT COUNT(*) FROM artists").fetchone()[0]
    total_perfs = conn.execute("SELECT COUNT(*) FROM performances").fetchone()[0]
    conn.close()

    print(f"\n{'=' * 50}")
    print(f"Total events:       {total_events}")
    print(f"Unique artists:     {total_artists}")
    print(f"Total performances: {total_perfs}")
    print(f"{'=' * 50}")

    export_csv()


def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else FIRST_YEAR
    end = int(sys.argv[2]) if len(sys.argv) > 2 else CURRENT_YEAR
    asyncio.run(run(start, end))


if __name__ == "__main__":
    main()
