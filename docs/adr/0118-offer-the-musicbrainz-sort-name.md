# ADR 0118: The tag editor offers the MusicBrainz sort name under the field

- **Status**: Accepted
- **Date**: 2026-11-30
- **Extends**: [0112](0112-sort-album-artist-from-musicbrainz.md) (the amber warning under Sort Album Artist), [0117](0117-sort-artist-lookup-and-unsaved-marker.md) (the lookup when the editor opens)

## Context

UC-1. The tag editor fills an empty Sort Album Artist from MusicBrainz only when it opens (0117). When the owner deleted the value afterwards, the line under the field said "No sort name. Choose a MusicBrainz release to fill it, or type one." although the sort name was already known. The owner asked for the line to offer the MusicBrainz version.

## Decision

- When the sort name of the album's MusicBrainz release is known in the editor and the field is empty, the line under the field says "No sort name. MusicBrainz: *name*." with a **Use it** link that puts the name in the field.
- When the field holds a different name, the amber "MusicBrainz: *name*" line gets the same **Use it** link.
- Use it only changes the field; Save writes it, and the unsaved-changes marker (0117) shows until then. Without a known MusicBrainz name the lines are unchanged.

## Consequences

- A deleted or wrong sort name is restored to MusicBrainz's with one click, without a new lookup.
