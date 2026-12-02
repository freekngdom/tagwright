# ADR 0120: The lyrics step searches lrclib for synced lyrics when the exact lookup has none

- **Status**: Accepted
- **Date**: 2026-12-02
- **Supersedes in part**: [0021](0021-lrclib-lyrics-search.md) (the statement that the pipeline fetches by exact lookup only and leaves a track without lyrics when that misses)

## Context

The lyrics step asks lrclib's exact endpoint `/api/get` (artist, title, album, duration) and takes the first record that answers. With no album match lrclib answers with its best single record, which can be a plain-text one while other records of the same recording are synced. For James Taylor, *Walking Man* (3:34), `/api/get` answered with a plain-only record of 213 s and the run wrote TXT, while `/api/search` listed more than a dozen synced records of 213 to 216 s, which the track editor's search ([0021](0021-lrclib-lyrics-search.md)) shows.

## Decision

- When the exact lookups give **no usable synced lyrics** (no record, a plain-only record, or invalid timestamps) and the record is not instrumental, the step asks **`/api/search`** once with the track's artist and title, the same endpoint and headers as the editor ([0044](0044-lrclib-application-id-no-key-setting.md)), through the same pacer, one request at a time.
- From the results it takes a record **with synced lyrics, not instrumental, within 3 s of the file's length** (the editor's "close" rule). Of those the one with **the same album** wins, then the closest length. No such record: the result of the exact lookup stands (plain text, or nothing).
- A search that gets no answer does not fail the track: what the exact lookup found stands, and the next run asks again.
- Unchanged: a track that already has LRC asks lrclib nothing; instrumental markers; the existing plain text is replaced only by synced lyrics from lrclib, as before.
- macOS port: needs the same change in its lyrics step.

## Consequences

- Tracks whose exact record is plain-only become LRC on the next run, also those that already hold TXT.
- A track lrclib has no synced lyrics for costs one more request per run; the pacer keeps the rate as before.
- Tests: `tests/test_lyrics.py` (`TestSearchFallback`).
