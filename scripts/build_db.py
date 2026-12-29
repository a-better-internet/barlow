"""Build data/barlow.db and CSV exports from data/tracklists.json.

Songs are matched across releases by a normalized title: case, punctuation,
spacing, a leading "The", and version tags such as "(Original)", "(Demo)",
"(Live)" or "(Instrumental)" are ignored. So "Wond In Will" and "Wondinwill"
are one song, as are "Columbus" and "Columbus (Vocals)".
"""
import csv, json, re, sqlite3, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

VERSION_TAGS = ("original", "demo", "live", "alternate", "instrumental", "strumental",
                "unlayered", "unedited collage", "vocals", "noises", "drums and vocal",
                "version 1", "complete", "fast", "bryan adams")
TAG_RE = re.compile(r"\s*\((%s)\)" % "|".join(VERSION_TAGS), re.I)

# Titles that look related but are not merged (e.g. a "II" part); noted instead.
POSSIBLY_RELATED = [
    ("ksensamy", "ksensamyii", "ksensaledo"),
    ("broken", "brokenii"),
    ("hn", "hn2"),
    ("bells", "raisethebells"),
    ("untitled", "untitledstumental"),
]


def song_key(title):
    t = title.replace("\u2019", "'")
    t = TAG_RE.sub("", t).lower()
    t = re.sub(r"^the ", "", t)
    return re.sub(r"[^a-z0-9]", "", t)


def version_of(title):
    m = TAG_RE.search(title)
    return m.group(1) if m else None


def canonical_title(titles):
    # The song's name as first listed, without its version tag.
    return TAG_RE.sub("", titles[0]).replace("\u2019", "'").strip()


def main():
    releases = json.loads((DATA / "tracklists.json").read_text())
    groups = {}
    for ri, rel in enumerate(releases):
        for ti, tr in enumerate(rel["tracks"]):
            groups.setdefault(song_key(tr["title"]), []).append((ri, ti))

    db_path = DATA / "barlow.db"
    db_path.unlink(missing_ok=True)
    db = sqlite3.connect(db_path)
    db.executescript("""
    CREATE TABLE releases (
        id INTEGER PRIMARY KEY, title TEXT NOT NULL, artist TEXT, discogs_url TEXT,
        track_count INTEGER);
    CREATE TABLE songs (
        id INTEGER PRIMARY KEY, title TEXT NOT NULL, match_key TEXT UNIQUE,
        release_count INTEGER, track_count INTEGER, releases TEXT,
        possibly_related TEXT);
    CREATE TABLE tracks (
        id INTEGER PRIMARY KEY,
        release_id INTEGER REFERENCES releases(id),
        song_id INTEGER REFERENCES songs(id),
        position TEXT, title_as_listed TEXT, version TEXT, duration TEXT, featuring TEXT,
        sort_order INTEGER);
    CREATE VIEW songs_on_multiple_releases AS
        SELECT * FROM songs WHERE release_count > 1 ORDER BY release_count DESC, title;
    """)
    for ri, rel in enumerate(releases, 1):
        db.execute("INSERT INTO releases VALUES (?,?,?,?,?)",
                   (ri, rel["title"], rel.get("artist"), rel.get("discogs_url"), len(rel["tracks"])))

    key_to_title = {}
    song_rows = []
    for key, occ in groups.items():
        key_to_title[key] = canonical_title([releases[r]["tracks"][t]["title"] for r, t in occ])
    for sid, (key, occ) in enumerate(sorted(groups.items(), key=lambda kv: key_to_title[kv[0]].lower()), 1):
        rel_ids = sorted({r for r, _ in occ})
        related = [k for grp in POSSIBLY_RELATED if key in grp for k in grp if k != key and k in groups]
        row = (sid, key_to_title[key], key, len(rel_ids), len(occ),
               "; ".join(releases[r]["title"] for r in rel_ids),
               "; ".join(key_to_title[k] for k in related) or None)
        song_rows.append(row)
        db.execute("INSERT INTO songs VALUES (?,?,?,?,?,?,?)", row)
        for r, t in occ:
            tr = releases[r]["tracks"][t]
            db.execute("INSERT INTO tracks (release_id, song_id, position, title_as_listed, version,"
                       " duration, featuring, sort_order) VALUES (?,?,?,?,?,?,?,?)",
                       (r + 1, sid, tr["position"], tr["title"], version_of(tr["title"]),
                        tr.get("duration"), tr.get("featuring"), t + 1))
    db.commit()

    with open(DATA / "songs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["song", "release_count", "track_count", "on_multiple_releases", "releases", "possibly_related"])
        for _, title, _, rc, tc, rels, rel2 in song_rows:
            w.writerow([title, rc, tc, "yes" if rc > 1 else "", rels, rel2 or ""])
    with open(DATA / "tracks.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["release", "position", "title_as_listed", "song", "version", "duration",
                    "featuring", "song_on_multiple_releases"])
        for row in db.execute("""SELECT r.title, t.position, t.title_as_listed, s.title, t.version,
                 t.duration, t.featuring, CASE WHEN s.release_count>1 THEN 'yes' ELSE '' END
                 FROM tracks t JOIN releases r ON r.id=t.release_id JOIN songs s ON s.id=t.song_id
                 ORDER BY r.id, t.sort_order"""):
            w.writerow([c or "" for c in row])
    n = db.execute("SELECT count(*) FROM songs").fetchone()[0]
    m = db.execute("SELECT count(*) FROM songs_on_multiple_releases").fetchone()[0]
    print(f"{len(releases)} releases, {sum(len(r['tracks']) for r in releases)} tracks, {n} songs, {m} on multiple releases")


if __name__ == "__main__":
    main()
