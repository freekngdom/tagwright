# ADR 0115: A compact top bar that fits at 1440 px

- **Status**: Accepted
- **Date**: 2026-11-30
- **Supersedes in part**: [0031](0031-top-bar-again.md) (15 px filter text, the app icon always shown, the Settings gear in the left zone, the search as an always visible field), [0095](0095-view-toggle-pill-beside-the-folder-switch.md) (the folder switch naming both folders, Settings after the search), [0068](0068-playback-can-always-be-stopped.md) (where the playback Stop button sits; it stays left of Settings)

## Context

The top bar's left zone is the width of the board: 840 px at 1440 px (the inspector's 600 px are the right zone), 880 px at 1600 px (720 px inspector, [0041](0041-wider-inspector.md)). Its contents needed about 1170 px at 1440 px after [0114](0114-optional-filter-in-the-top-bar.md) added the fifth filter, and already about 1050 px before; the overflow pushed the right zone, the library status and the pipeline status, partly or wholly off the screen. Tighter padding alone gave back about 70 px. The owner chose to compact the bar rather than replace the filter pills with a menu or hide the counts.

## Decision

- **Filter pills**: 13 px medium text, 8 px side padding, 4 px between the label and its count. Labels, counts, order, the active style and the sort cycling are unchanged.
- **Folder switch**: the pill shows the switch and the name of the **active** folder only (Staging or Library), 13 px. Its tooltip and `aria` text are unchanged.
- **Search**: below 1800 px viewport width it is a round **search icon** (36 px, white, slate-300 border) after the view toggle. Clicking it or ⌘K opens the field, 288 px wide, laid over the folder switch, Rescan and the view toggle, with the focus in it. It closes when it loses the focus while empty; while it holds text it stays open. From 1800 px up the field is always shown and shrinks (to 80 px at least) before anything else moves.
- **App icon**: shown from 1800 px up only.
- **Settings** moves to the right end of the right zone (after the pipeline status and its Stop button). The **playback Stop** button moves with it and stays directly left of Settings.
- Gaps in the bar are 4 px and its left padding 16 px.
- Checked widths: nothing overflows at 1440, 1600 and 1800 px, with three-digit counts on every filter, with the search open, and with both Stop buttons shown.

## Consequences

- The right zone always starts at the inspector's left edge again, so the library and pipeline status are always visible.
- At 1440 px the search needs one click or ⌘K before typing.
