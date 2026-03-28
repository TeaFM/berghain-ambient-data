"""Export SQLite database to static JSON files for the web app."""

import json
import os
import sqlite3
from collections import defaultdict
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "berghain.db")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "web", "static", "data")

RECURRING_KEYWORDS = ("finest", "perlonized", "kompaktorama", "säule", "saule")


def _connect():
    return sqlite3.connect(DB_PATH)


def _parse_date(raw: str) -> str:
    """Parse 'Fri, 6 Jan 2006' to '2006-01-06'.

    Some recent entries lack a year (e.g. 'Fri, 13 Feb'). For those we
    infer the year from surrounding data — the last batch of events in
    the DB are 2025, so we default to 2025.
    """
    s = raw.strip()
    try:
        return datetime.strptime(s, "%a, %d %b %Y").strftime("%Y-%m-%d")
    except ValueError:
        pass
    # Try without year, default to 2025
    try:
        dt = datetime.strptime(s, "%a, %d %b")
        return dt.replace(year=2025).strftime("%Y-%m-%d")
    except ValueError:
        return s


def _classify(name: str) -> str:
    low = name.lower()
    if "klubnacht" in low:
        return "klubnacht"
    if any(kw in low for kw in RECURRING_KEYWORDS):
        return "recurring"
    return "oneoff"


def _write(filename: str, data):
    path = os.path.join(OUT_DIR, filename)
    with open(path, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    size_kb = os.path.getsize(path) / 1024
    print(f"  {filename}: {size_kb:.1f} KB")


def export():
    os.makedirs(OUT_DIR, exist_ok=True)
    db = _connect()
    db.row_factory = sqlite3.Row

    print("Exporting JSON data...")

    # ------------------------------------------------------------------
    # events.json
    # ------------------------------------------------------------------
    rows = db.execute(
        """
        SELECT e.id, e.ra_url, e.name, e.date, e.attendance,
               GROUP_CONCAT(p.artist_id) AS artist_ids
        FROM events e
        LEFT JOIN performances p ON p.event_id = e.id
        GROUP BY e.id
        ORDER BY e.id
        """
    ).fetchall()

    events = []
    for r in rows:
        aid_str = r["artist_ids"]
        artist_ids = [int(x) for x in aid_str.split(",")] if aid_str else []
        events.append(
            {
                "id": r["id"],
                "url": r["ra_url"],
                "name": r["name"],
                "date": _parse_date(r["date"]),
                "dateDisplay": r["date"],
                "attendance": r["attendance"],
                "type": _classify(r["name"]),
                "artistIds": artist_ids,
            }
        )
    _write("events.json", events)

    # ------------------------------------------------------------------
    # artists.json
    # ------------------------------------------------------------------
    perf_rows = db.execute(
        """
        SELECT p.artist_id, a.name, e.date
        FROM performances p
        JOIN artists a ON a.id = p.artist_id
        JOIN events e ON e.id = p.event_id
        ORDER BY p.artist_id
        """
    ).fetchall()

    # Accumulate per-artist stats in one pass
    artist_data: dict[int, dict] = {}
    for r in perf_rows:
        aid = r["artist_id"]
        iso = _parse_date(r["date"])
        year = iso[:4]
        if aid not in artist_data:
            artist_data[aid] = {
                "id": aid,
                "name": r["name"],
                "gigs": 0,
                "firstDate": iso,
                "lastDate": iso,
                "yearly": defaultdict(int),
            }
        d = artist_data[aid]
        d["gigs"] += 1
        if iso < d["firstDate"]:
            d["firstDate"] = iso
        if iso > d["lastDate"]:
            d["lastDate"] = iso
        d["yearly"][year] += 1

    artists = []
    for aid in sorted(artist_data):
        d = artist_data[aid]
        d["yearly"] = dict(sorted(d["yearly"].items()))
        artists.append(d)
    _write("artists.json", artists)

    # ------------------------------------------------------------------
    # coplay.json
    # ------------------------------------------------------------------
    coplay_rows = db.execute(
        """
        SELECT p1.artist_id AS a, p2.artist_id AS b, COUNT(*) AS cnt
        FROM performances p1
        JOIN performances p2 ON p1.event_id = p2.event_id AND p1.artist_id < p2.artist_id
        GROUP BY p1.artist_id, p2.artist_id
        HAVING cnt >= 2
        """
    ).fetchall()

    coplay_map: dict[str, list] = defaultdict(list)
    for r in coplay_rows:
        coplay_map[str(r["a"])].append([r["b"], r["cnt"]])
        coplay_map[str(r["b"])].append([r["a"], r["cnt"]])

    # Prune to top 30 per artist (by shared count desc)
    for aid in coplay_map:
        coplay_map[aid].sort(key=lambda x: -x[1])
        coplay_map[aid] = coplay_map[aid][:30]

    _write("coplay.json", dict(coplay_map))

    # ------------------------------------------------------------------
    # stats.json
    # ------------------------------------------------------------------
    total_events = db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    total_artists = db.execute("SELECT COUNT(*) FROM artists").fetchone()[0]
    total_performances = db.execute("SELECT COUNT(*) FROM performances").fetchone()[0]

    event_year_rows = db.execute("SELECT date FROM events").fetchall()
    events_per_year: dict[str, int] = defaultdict(int)
    for r in event_year_rows:
        year = _parse_date(r["date"])[:4]
        events_per_year[year] += 1

    artist_year_rows = db.execute(
        """
        SELECT DISTINCT p.artist_id, e.date
        FROM performances p
        JOIN events e ON e.id = p.event_id
        """
    ).fetchall()
    artists_per_year: dict[str, set] = defaultdict(set)
    performances_per_year: dict[str, int] = defaultdict(int)
    for r in artist_year_rows:
        year = _parse_date(r["date"])[:4]
        artists_per_year[year].add(r["artist_id"])

    perf_year_rows = db.execute(
        "SELECT e.date FROM performances p JOIN events e ON e.id = p.event_id"
    ).fetchall()
    for r in perf_year_rows:
        year = _parse_date(r["date"])[:4]
        performances_per_year[year] += 1

    avg_lineup: dict[str, float] = {}
    for year in sorted(events_per_year):
        ec = events_per_year[year]
        pc = performances_per_year.get(year, 0)
        avg_lineup[year] = round(pc / ec, 1) if ec else 0

    stats = {
        "totalEvents": total_events,
        "totalArtists": total_artists,
        "totalPerformances": total_performances,
        "eventsPerYear": dict(sorted(events_per_year.items())),
        "artistsPerYear": {k: len(v) for k, v in sorted(artists_per_year.items())},
        "avgLineupPerYear": avg_lineup,
    }
    _write("stats.json", stats)

    db.close()
    print("Done.")


if __name__ == "__main__":
    export()
