# Lou Barlow / Sentridoh song database

Every song on these releases, with each release a song appears on:

- Lou B's Wasted Pieces '87 - '93
- Winning Losers (A Collection Of Home Recordings 89-93)
- Germs
- Demohs
- Last Of The Losers
- Original Losing Losers
- Really Insane
- Child of the Apocalypse (disc 2)

There are 8 releases, 162 tracks and 141 distinct songs. 16 songs appear on more than one release.

## Files

- `data/songs.csv`: one row per song, listing its releases. `on_multiple_releases` is `yes` for songs on more than one.
- `data/tracks.csv`: every track as listed, in release order, with the song it belongs to.
- `data/barlow.db`: SQLite database with the tables `releases`, `songs` and `tracks`, plus the view `songs_on_multiple_releases`.
- `data/tracklists.json`: the source tracklists, typed in from the provided document.
- `scripts/build_db.py`: rebuilds the database and CSVs from the JSON: `python3 scripts/build_db.py`.

## Songs on more than one release

| Song | Releases |
|---|---|
| Afraid Of Babies | Original Losing Losers; Really Insane |
| Brand New Love | Really Insane; Child of the Apocalypse |
| Cello | Lou B's Wasted Pieces '87 - '93; Really Insane |
| Chokechain | Winning Losers (A Collection Of Home Recordings 89-93); Really Insane |
| Columbus | Original Losing Losers; Child of the Apocalypse |
| Heartness Crane | Lou B's Wasted Pieces '87 - '93; Really Insane |
| High School | Winning Losers (A Collection Of Home Recordings 89-93); Really Insane |
| I Believe In Fate | Demohs; Child of the Apocalypse |
| It's So Hard | Demohs; Child of the Apocalypse |
| Not Nice To Be Nice | Winning Losers (A Collection Of Home Recordings 89-93); Really Insane |
| Organ | Lou B's Wasted Pieces '87 - '93; Really Insane |
| Sacred Attention | Last Of The Losers; Child of the Apocalypse |
| Strange Love | Original Losing Losers; Really Insane |
| The Free Man | Original Losing Losers; Really Insane |
| The Freed Pig | Demohs; Original Losing Losers |
| Wond In Will | Original Losing Losers; Really Insane |

## How songs are matched

Two tracks count as one song when their titles match after ignoring case, punctuation, spacing, a leading "The", and version tags like "(Original)", "(Demo)", "(Live)", "(Alternate)", "(Instrumental)", "(strumental)" or "(Vocals)". So "Wond In Will" matches "Wondinwill", and "Brand New Love (strumental)" matches "Brand New Love (Instrumental)".

These titles look related but were **not** merged. Each is cross-referenced in the `possibly_related` column:

- K-Sensa-My / K-Sensa-My II / K-Sensa-Ledo
- Broken (Drums And Vocal) / Broken II
- HN / HN 2
- Bells / Raise The Bells
- Untitled / Untitled Stumental

## Notes on the source

- Wasted Pieces and Winning Losers had no track positions, so their tracks are numbered in order.
- On Original Losing Losers, "Commercial" had no position and is taken as A1. On Child of the Apocalypse, "Poledo (Unedited Collage)" is taken as 2-1.
- "Cello" is counted as the last track of Wasted Pieces.
- The Early 80s Core and Weed Forestin' releases weren't in the document, so they are not included. "Weed Forestin'" the song is included, from Original Losing Losers.

## Web page

`web/index.html` is a searchable page for the database. It has no other files and runs from the HTML alone. After changing `data/tracklists.json`, run both scripts to rebuild the database and the page:

```bash
python3 scripts/build_db.py && python3 scripts/build_page.py
```
