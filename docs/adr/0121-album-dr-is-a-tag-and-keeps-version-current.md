# ADR 0121: Album DR is shown only from `ALBUM_DR`, and a changed `ALBUM_DR` refreshes `VERSION`

- **Status**: Accepted
- **Date**: 2026-12-04
- **Supersedes in part**: [0054](0054-album-status-and-steps-consolidated.md) (the sentence "Album DR is `ALBUM_DR`, falling back to the rounded mean of the track `DYNAMIC_RANGE` values"; also in the older [0006](0006-status-model-and-pipeline-steps.md)) and [0051](0051-run-a-single-pipeline-step.md) (a double click on Dynamic range runs only that step)

## Context

*One Man Dog* (James Taylor, Audio Fidelity) showed DR13 on its card but an empty DR in `albums.csv` and the web UI table. The files had `DYNAMIC_RANGE` on every track and no `ALBUM_DR`: the card computed a mean of the track values, the CSV export read the tag only. After the owner ran the Dynamic range step, `ALBUM_DR` was written but `VERSION` (`<year> DR<xx> <format> ...`, written only by the Discogs tags step from `ALBUM_DR`) stayed without `DR13`, because a single-step run does not run the Tags step, and nothing marked it as out of date.

## Decision

- **No invented values.** The card, the inspector and the library list show the album DR from the `ALBUM_DR` tag of the first file and nothing else. The fallback to the mean of the track values is removed. An album without `ALBUM_DR` shows no DR, like the CSV export.
- **A changed `ALBUM_DR` refreshes `VERSION`.** When a run of only the Dynamic range step (ADR 0051) has changed `ALBUM_DR` (first written, or another value), the same job then runs the Discogs tags step, which rewrites `VERSION`, and ends with the file rename as every Tags run does. A DR run that leaves `ALBUM_DR` as it was does not. A full run needs nothing: Dynamic range comes before Discogs tags.
- **A stale `VERSION` is an open item.** The Tags and cover step is not done, on every track, when the `DR<xx>` in `VERSION` differs from `ALBUM_DR`, when `ALBUM_DR` is set and `VERSION` has no `DR<xx>`, or when `VERSION` has a `DR<xx>` and `ALBUM_DR` is unset. Its label is the existing "Tags incomplete", and Run fixes repairs it. A track without `VERSION` is not judged by this rule (the required-tags rule already reports it). Albums fixed before `ALBUM_DR` existed show this once until their next Run fixes.

## Consequences

- The DR column and the card agree with the CSV and with what the files hold; a missing `ALBUM_DR` is visible as missing.
- A single DR run on a library album costs one Discogs request when `ALBUM_DR` changed.
- `../tagwright-macos` takes these ADRs as its specification: its album DR display and status must follow this one too.
