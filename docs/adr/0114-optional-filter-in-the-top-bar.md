# ADR 0114: An "Optional" filter in the top bar

- **Status**: Accepted
- **Date**: 2026-11-30
- **Supersedes in part**: [0031](0031-top-bar-again.md) (the four filters of the top bar's left zone)

## Context

UC-1 and UC-8. Optional items ([0054](0054-album-status-and-steps-consolidated.md)), today only missing lyrics, do not keep an album from **Fixed**: they show as blue pills under the card and in the inspector's blue **Optional** box. Such albums are listed under Fixed together with albums that have nothing open, and no filter or search finds them, so the owner had to scroll through Fixed to find the blue lines. The owner asked for a filter.

## Decision

- The top bar has a fifth filter, **Optional**, after **Fixed**, styled and counted like the others: All albums, Needs input, Incomplete, Fixed, Optional.
- It lists the **Fixed albums with at least one optional missing item** (`missing` entries with `optional: true`). It is a view on Fixed, not a status: those albums stay Fixed, are still counted under Fixed, and can still move. No status, step or summary changes, and the server is unchanged.
- Clicking the active filter again cycles the sort, as for the other filters. The search narrows it like the others.
- The navigation stays the only filter (0031); this adds a filter to it, not filter tabs or a stats bar.

## Consequences

- An Incomplete album that also lacks lyrics is not listed under Optional: its required items come first and it is found under Incomplete.
- Any later optional item (for example a missing sort artist) appears under this filter without a change here.
