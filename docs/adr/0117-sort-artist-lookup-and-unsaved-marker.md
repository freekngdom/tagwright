# ADR 0117: A light sort-artist lookup in the tag editor, and an unsaved-changes marker

- **Status**: Accepted
- **Date**: 2026-11-30
- **Supersedes in part**: [0112](0112-sort-album-artist-from-musicbrainz.md) (the tag editor reading the sort name from the full release lookup), [0116](0116-sort-artist-checked-on-every-scan.md) (a lookup in the tag editor refreshing a known sort name)

## Context

UC-1. The tag editor fills an empty Sort Album Artist from the album's MusicBrainz release when it opens (0112). It used the full release lookup, which needs recordings, labels and links; on 2026-11-30 MusicBrainz answered that request in about 37 s, past the client's 20 s timeout, and the editor showed "No sort name" with no hint that the lookup had failed. The owner asked for the field to be filled on open, and for a visible reminder to save before closing, since the filled value is written only by Save.

## Decision

- **`GET /api/musicbrainz/sort?id=<release ID>`** returns `{artist_sort}`: the sort name remembered in `mb-sort-names.json` (0116) when it is known and not empty, else one lookup of the release with only its artist credit (`inc=artist-credits`), which is then remembered. A release MusicBrainz does not know answers an empty name (and is remembered as such, like in 0116's pass). A malformed ID is a 400; an unreachable MusicBrainz is the usual HTTP error.
- The tag editor calls it when it opens an album that has a MusicBrainz release ID, and fills an empty Sort Album Artist with the answer, as before. While it waits the field says "Looking up the sort name on MusicBrainz…"; when the lookup fails it says "MusicBrainz did not answer" with a **Try again** link.
- **Unsaved changes**: while any field or track differs from the files (a filled sort name included), the tag editor's footer shows "Unsaved changes: Save keeps them, Cancel discards them." in amber at its left, and the Save button has an amber ring. Closing is not blocked.

## Consequences

- A sort name already known from the background pass appears at once, without a request.
- A known sort name is no longer refreshed by opening the tag editor; choosing or applying the release again (the full lookup) refreshes it, or removing `mb-sort-names.json`.
