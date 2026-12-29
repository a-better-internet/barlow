"""Embed the song database into web/index.html. Run after build_db.py."""
import json, re, sqlite3, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHORT = {
    "Lou B's Wasted Pieces '87 - '93": "Wasted Pieces",
    "Winning Losers (A Collection Of Home Recordings 89-93)": "Winning Losers",
    "Original Losing Losers": "Original Losing Losers",
}

db = sqlite3.connect(ROOT / "data" / "barlow.db")
releases = [{"title": t, "short": SHORT.get(t, t), "artist": a, "url": u, "count": c}
            for _, t, a, u, c in db.execute("SELECT id, title, artist, discogs_url, track_count FROM releases ORDER BY id")]
songs = []
for sid, title, related in db.execute("SELECT id, title, possibly_related FROM songs ORDER BY title COLLATE NOCASE"):
    tracks = [{"r": r - 1, "pos": p, "listed": l, "dur": d, "feat": f, "n": n}
              for r, p, l, d, f, n in db.execute(
                  "SELECT release_id, position, title_as_listed, duration, featuring, sort_order"
                  " FROM tracks WHERE song_id=? ORDER BY release_id, sort_order", (sid,))]
    songs.append({"title": title, "releases": sorted({t["r"] for t in tracks}), "tracks": tracks,
                  "related": related.split("; ") if related else []})

blob = json.dumps({"releases": releases, "songs": songs}, ensure_ascii=False, separators=(",", ":"))
blob = blob.replace("</", "<\\/")
page = ROOT / "web" / "index.html"
html = page.read_text()
html = re.sub(r'(<script id="data" type="application/json">).*?(</script>)',
              lambda m: m.group(1) + blob + m.group(2), html, count=1, flags=re.S)
page.write_text(html)
print(f"embedded {len(songs)} songs, {len(releases)} releases ({len(blob)} bytes)")
