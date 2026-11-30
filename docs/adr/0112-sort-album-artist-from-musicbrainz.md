# ADR 0112: Sort Album Artist in the tag editor, filled from MusicBrainz

- **Status**: Accepted
- **Date**: 2026-11-30
- **Supersedes in part**: [0014](0014-internal-tag-editor.md) (the Album tab's field list), [0023](0023-musicbrainz-release-search.md) (the "filled only where the tag is empty" list), [0053](0053-discogs-search-and-assignment-consolidated.md) (`ALBUMARTISTSORT` in the "not imported" list: Discogs still does not set it, MusicBrainz now does)

## Context

UC-7 and UC-11. Players sort artists by `ALBUMARTISTSORT` ("Taylor, James", "Beatles, The"). Tagwright never wrote it: Discogs has no sort names, and the tag was only visible read-only on the Other tab ([0057](0057-tag-editor-tabs-and-other-tags.md)). MusicBrainz has a curated `sort-name` for every artist, and the release lookup Tagwright already makes (`inc=artist-credits`) returns it, so an album with a MusicBrainz release ID can get the sort name without guessing and without an extra request. A search by artist name alone is ambiguous (several artists share a name), so albums without a MusicBrainz release ID get no suggestion. The owner asked for the field, the MusicBrainz fill and a warning.

## Decision

- **A user-owned tag**: `ALBUMARTISTSORT` is a plain album field (`ALBUM_FIELDS`), written to every file, an emptied field removes it. `fixtags.py` does not touch it; automation never overwrites a value that is set ([0014](0014-internal-tag-editor.md)).
- **Tag editor, Album tab**: a field **Sort Album Artist** directly below **Album Artist Override** (the cell to its right stays empty).
- **The MusicBrainz sort name** of a release is the artist credit with each artist's `sort-name` and the credit's join phrases: "Simon & Garfunkel" credited as two artists gives "Simon, Paul & Garfunkel, Art". `GET /api/musicbrainz/release` returns it as `artist_sort`.
- **Filled when empty**: when the album has a `MUSICBRAINZ_ALBUMID` and the field is empty, the tag editor puts the MusicBrainz sort name in the field when it opens; it is written on **Save**, like a typed value. The MusicBrainz **Apply** ([0023](0023-musicbrainz-release-search.md)) also writes it to files where `ALBUMARTISTSORT` is empty.
- **Amber warning** under the field (the amber "Warning" tone of [0083](0083-inspector-note-boxes-and-year-mismatch.md), as small text): "No sort name. Choose a MusicBrainz release to fill it, or type one." when it is empty; "MusicBrainz: <name>" when it differs from the MusicBrainz sort name. A field just filled from MusicBrainz shows "Filled from MusicBrainz; saved with Save." in the normal small print instead. A failed MusicBrainz lookup shows only the empty warning, never a difference.
- The warning is in the tag editor only. It is not an album issue, does not change any status ([0006](0006-status-model-and-pipeline-steps.md)) and does not stop the move.

## Consequences

- Albums with a MusicBrainz release get their sort name by opening the tag editor and saving, or by applying the release again.
- Opening the tag editor of an album with a MusicBrainz release ID makes one MusicBrainz request (cached for the life of the process, rate limited as in 0023).
- `ARTISTSORT` (per track) stays out; it can follow the same way in a later ADR.
