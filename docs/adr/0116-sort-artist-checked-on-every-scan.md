# ADR 0116: Missing or different sort artists show up on every scan

- **Status**: Accepted
- **Date**: 2026-11-30
- **Extends**: [0112](0112-sort-album-artist-from-musicbrainz.md) (the warning in the tag editor), [0114](0114-optional-filter-in-the-top-bar.md) (the Optional filter)

## Context

UC-1 and UC-8. Since [0112](0112-sort-album-artist-from-musicbrainz.md) the tag editor warns when Sort Album Artist (`ALBUMARTISTSORT`) is empty or differs from the album's MusicBrainz release. The warning is only seen when the editor is opened, one album at a time. The owner asked for missing and wrong sort names to show up when the library is (re)scanned, so they can be found across the library.

Checking against MusicBrainz needs one release lookup per album. [0083](0083-inspector-note-boxes-and-year-mismatch.md) kept such lookups out of the album list because they are too slow for a whole library done at once; at one request per second (the MusicBrainz rate limit, [0023](0023-musicbrainz-release-search.md)) a library of 900 albums takes about 17 minutes.

## Decision

- **Two optional items** ([0054](0054-album-status-and-steps-consolidated.md)), shown like missing lyrics: a blue pill under the card, a line in the inspector's blue **Optional** box, and listed by the **Optional** filter. They neither block **Fixed** nor the move, and change no status or step.
  - **No sort artist**: tracks without `ALBUMARTISTSORT`. Read from the tags with the rest of the summary, for every album that has a Discogs release ID (like the other missing items, [0039](0039-incomplete-and-what-is-missing.md)).
  - **Sort artist differs**: the first file's `ALBUMARTISTSORT` is set and is not the sort name of the album's MusicBrainz release (the credit's sort names and join phrases, as in 0112). Only for albums with a `MUSICBRAINZ_ALBUMID` whose sort name is known.
- **The known sort names** are kept in `DATA_DIR/mb-sort-names.json` (release ID → sort name). Every MusicBrainz release lookup the app makes updates it (the tag editor, choosing or applying a release). A background pass after each summary pass ([0067](0067-stored-album-summaries.md)) looks up the library albums whose release is not in it yet, one after the other through the rate-limited client; a release MusicBrainz does not know is stored as empty and not asked again. When MusicBrainz cannot be reached the pass stops and the next one retries. Known names are not refreshed on their own; a lookup in the tag editor refreshes one.
- The comparison is made when a summary is served, not stored in it, so a newly known sort name shows without reading the album's files again.
- Clicking either item in the inspector opens the tag editor's album tab, where Sort Album Artist is filled or corrected (0112). The **Run fixes** button is not offered for these items: the pipeline does not write the sort artist.

## Consequences

- After the update every album summary is read once more (the summary gains the sort artist), and the first background pass needs about one second per library album with a MusicBrainz ID; afterwards only new releases are looked up.
- Albums with no MusicBrainz ID can show **No sort artist** but never **Sort artist differs**.
- A sort name changed on MusicBrainz is noticed only after the release is looked up again in the tag editor or after the data file is removed.
