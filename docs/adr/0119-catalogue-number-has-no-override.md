# ADR 0119: The catalogue number is led by Discogs and has no override

- **Status**: Accepted
- **Date**: 2026-12-02
- **Supersedes in part**: [0080](0080-discogs-leads-album-level-tags.md) (`CATALOGNUMBER_OVERRIDE` and the rule that an assignment leaves a catalogue number whose override is set) and [0014](0014-internal-tag-editor.md) (the Album tab's "Catalog # Override" field)

## Context

[0080](0080-discogs-leads-album-level-tags.md) made a Discogs assignment overwrite `CATALOGNUMBER` and added `CATALOGNUMBER_OVERRIDE` to protect hand-set values. No use case in [0002](0002-purpose-scope-and-use-cases.md) asks for it: the number is a fact about the release, and Discogs holds it. The override did harm. A wrong value survives every assignment and Run fixes, nothing flags it, and the right number stays in `ALBUM_RELEASE_CATALOGNUMBERS` and `CATALOG`. Four DCC Gold Discs carried the text "DCC 24 KT Gold Disc" there (Hotel California, Their Greatest Hits 1971-1975, Made In Japan, The Cars Greatest Hits), so their version strings and folder names were wrong. The text is an album format, as on Eldorado. Format already lost its override in [0097](0097-album-format-is-a-plain-field.md).

## Decision

- **No catalogue number override.** `CATALOGNUMBER_OVERRIDE` is no longer read or written, and `POST /api/tags` ignores it.
- A Discogs assignment **always writes `CATALOGNUMBER` from the release** (Discogs' own `none` when it has no number, [0047](0047-a-real-catalogue-number-replaces-none.md); the other spellings are removed) and removes a legacy `CATALOGNUMBER_OVERRIDE`.
- The Album tab shows **Catalog #** as a read-only field with the files' `CATALOGNUMBER`, like Year Release; it is not editable. A wrong number is corrected on Discogs and the release assigned again; text that belongs to the format or the edition goes into Album Format or Album Edition.
- An album that still carries a legacy `CATALOGNUMBER_OVERRIDE` keeps its `CATALOGNUMBER` until the next assignment replaces both.
- macOS port: needs the same change (Tag Editor field, assignment).

## Consequences

- The catalogue number can no longer disagree with Discogs by hand; the version string and folder name follow it.
- Albums with no Discogs release cannot be fixed anyway ([0006](0006-status-model.md)), so nothing is lost for them.
- Tests: `tests/test_assign.py`.
