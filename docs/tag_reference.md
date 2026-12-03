# Tag reference

Every tag Tagwright reads or writes, who owns it, and how it relates to the others. Keys are UPPERCASE ([ADR 0004](adr/0004-pipeline-engine-reuses-discogs-scripts.md)). On MP3 the same keys are mapped to ID3 frames, with `TXXX` frames for the rest ([ADR 0059](adr/0059-mp3-support.md)).

> **Behaviour is decided in the ADRs.** This page is a map, not the specification. When the two disagree, the ADR wins; report the page as stale.

## Contents

1. [How to read this page](#how-to-read-this-page)
2. [Who owns a tag](#who-owns-a-tag)
3. [Album settings you edit](#album-settings-you-edit)
4. [Track tags](#track-tags)
5. [Catalogue number and IDs](#catalogue-number-and-ids)
6. [Written by the Discogs tags step](#written-by-the-discogs-tags-step)
7. [Filled from Discogs by the assignment](#filled-from-discogs-by-the-assignment)
8. [Discogs families](#discogs-families)
9. [MusicBrainz](#musicbrainz)
10. [Measured and fetched by the pipeline](#measured-and-fetched-by-the-pipeline)
11. [Legacy tags that are removed](#legacy-tags-that-are-removed)

## How to read this page

| Column | Meaning |
|---|---|
| **Access** | `R/W` = editable in the tag editor (or its lyrics editor). `R/O` = shown read-only; a run or an assignment writes it, you cannot. |
| **Source** | `Discogs`, `MusicBrainz`, `Manual` (you type it), `Tool` (`drcalc`, `rsgain`, `fpscan`), `lrclib` (lyrics service). `Discogs, then manual` = Discogs fills it when empty, you may overwrite it. |
| **Rule** | How the tag is written: **leads** = replaced on every assignment; **fills** = written only when empty; **owns** = a pipeline step writes it on every run. |

## Who owns a tag

Two rules from [ADR 0004](adr/0004-pipeline-engine-reuses-discogs-scripts.md) and [ADR 0014](adr/0014-internal-tag-editor.md) hold for every tag below:

- A tag a tool or Discogs owns is **never editable**. To change it, change the release or the input tag it is computed from.
- A tag you own is **never overwritten by automation**. The pipeline only reads it.

```mermaid
flowchart LR
	subgraph You["You (manual)"]
		AAO[ALBUM_ARTIST_OVERRIDE]
		ATO[ALBUM_TITLE_OVERRIDE]
		AF[ALBUM_FORMAT]
		AE[ALBUM_EDITION]
		MBID[MUSICBRAINZ_ALBUMID]
	end
	subgraph Discogs
		CAT[CATALOGNUMBER]
		REL[DISCOGS_RELEASE_ID]
		DATA[ALBUM_RELEASE_*, ALBUM_CREDIT_*, DISCOGS_*]
	end
	DR[ALBUM_DR from drcalc]
	AAO --> ALBUMARTIST
	ATO --> ALBUM
	REL --> DATA
	REL --> CAT
	AF --> VERSION
	AE --> VERSION
	CAT --> VERSION
	DR --> VERSION
	DATA --> VERSION
	MBID --> LANG[LYRICS_LANGUAGE]
```

## Album settings you edit

The Album tab of the tag editor ([ADR 0014](adr/0014-internal-tag-editor.md)). These are the only album tags you can change; the pipeline reads them and never overwrites them.

| Tag | Access | Source | Rule | What it is | Related to |
|---|---|---|---|---|---|
| `ALBUM_ARTIST_OVERRIDE` | R/W | Manual | owned by you | Album artist to use instead of the Discogs one. | Also written to `ALBUMARTIST` at once. Clearing it restores the Discogs artist. |
| `ALBUM_TITLE_OVERRIDE` | R/W | Manual | owned by you | Album title to use instead of the Discogs master title. | Also written to `ALBUM` at once. Clearing it restores the Discogs title. |
| `ALBUM_FORMAT` | R/W | Discogs, then manual | fills on assignment ([0080](adr/0080-discogs-leads-album-level-tags.md), [0097](adr/0097-album-format-is-a-plain-field.md)) | CD, SACD, Vinyl, ... Must not be empty; the Discogs step writes `CD` when it is. | Part of `VERSION`. |
| `ALBUM_EDITION` | R/W | Manual | owned by you | Edition text, for example `Deluxe`. | Part of `VERSION`; a change rewrites `VERSION` at once ([0049](adr/0049-tag-edits-refresh-the-version-at-once.md)). |
| `ALBUMARTISTSORT` | R/W | MusicBrainz, then manual | fills when empty ([0112](adr/0112-sort-album-artist-from-musicbrainz.md), [0116](adr/0116-sort-artist-checked-on-every-scan.md)) | Sort name of the album artist, for example `Eagles, The`. | Offered from MusicBrainz in the editor ([0118](adr/0118-offer-the-musicbrainz-sort-name.md)); a missing one marks the album. |
| `MUSICBRAINZ_ALBUMID` | R/W via dialog | Manual (MusicBrainz dialog) | owned by you | The MusicBrainz release the album is anchored to. | Anchors `LYRICS_LANGUAGE` and every other [MusicBrainz tag](#musicbrainz). Set through the MusicBrainz dialog, not typed ([0023](adr/0023-musicbrainz-release-search.md)). |

## Track tags

The Tracks tab and the track assignment ([ADR 0013](adr/0013-discogs-track-assignment.md), [0015](adr/0015-track-playback-and-track-edit.md)). `TITLE`, `ARTIST`, `TRACKNUMBER`, `DISCNUMBER`, `ALBUM` and `ALBUMARTIST` are required: a save that would empty one is refused ([0100](adr/0100-credits-one-value-per-name.md)).

| Tag | Access | Source | Rule | What it is | Related to |
|---|---|---|---|---|---|
| `TITLE` | R/W | Discogs, then manual | assignment writes it when "Import song titles" is on | Track title. | File name ([0010](adr/0010-bliss-file-naming.md)) is renamed after a change. |
| `ARTIST` | R/W | Discogs, then manual | assignment fills it; with a MusicBrainz match it follows the title ([0080](adr/0080-discogs-leads-album-level-tags.md)) | Track artist. | File name. |
| `TRACKNUMBER` | R/W | Discogs, then manual | assignment renumbers 1..n per disc | Track number on its disc. | `TRACKTOTAL`, `TOTALTRACKS`. |
| `DISCNUMBER` | R/W | Discogs, then manual | assignment writes it | Disc number. | `DISCTOTAL`, `TOTALDISCS`, the disc subtitle. |
| `TRACKTOTAL`, `TOTALTRACKS` | R/O | Discogs (assignment) | written together | Tracks on that disc. Two spellings, kept equal. | `TRACKNUMBER`. |
| `DISCTOTAL`, `TOTALDISCS` | R/O | Discogs (assignment) | written together | Number of discs. Two spellings, kept equal. | `DISCNUMBER`. |
| `SET SUBTITLE` | R/W | Discogs (heading), then manual | assignment writes it from the track-list heading ([0081](adr/0081-subtitle-dividers-in-track-lists.md)) | The disc's or section's own title. | The Discogs step copies it to `DISCSUBTITLE`. |
| `DISCSUBTITLE` | R/W | Copy of `SET SUBTITLE` | owned by the step; saved equal to `SET SUBTITLE` | Disc title Roon shows in a box set. | Removed when `SET SUBTITLE` is empty. |
| `ALBUMARTIST` | R/O | Discogs, or `ALBUM_ARTIST_OVERRIDE` | leads on assignment ([0079](adr/0079-discogs-assignment-sets-the-album-artist.md)) | Album artist as players see it. | Edited through the override. |
| `ALBUM` | R/O | Discogs master title, or `ALBUM_TITLE_OVERRIDE` | owned by the step | Album title as players see it. | Edited through the override; also in `VERSION`'s album line. |
| `LYRICS` | R/W per track | lrclib, then manual | the lyrics step writes it; the lyrics editor changes it ([0021](adr/0021-lrclib-lyrics-search.md), [0120](adr/0120-lyrics-step-searches-for-synced-lyrics.md)) | Plain text or synced LRC. The badge shows `LRC`, `TXT`, `INS` or `---`. | `LYRICS_LANGUAGE`. |
| `LYRICS_LANGUAGE` | R/O | MusicBrainz | owned by the Discogs step ([0023](adr/0023-musicbrainz-release-search.md)) | Language of the track's lyrics. | Needs `MUSICBRAINZ_ALBUMID` and the track's `MUSICBRAINZ_RELEASETRACKID`. |

### Credits

Per track, one value per name ([ADR 0100](adr/0100-credits-one-value-per-name.md)). Filled when empty; a re-assignment replaces only what the previous release itself had filled ([0048](adr/0048-reassignment-replaces-what-the-previous-release-filled.md)).

| Tag | Access | Source | What it is |
|---|---|---|---|
| `COMPOSER` | R/W | Discogs | Written-by, composed-by, songwriter credits. |
| `LYRICIST` | R/W | Discogs | Lyrics-by, words-by credits. |
| `ARRANGER` | R/W | Discogs | Arranged-by credits. |
| `CONDUCTOR` | R/W | Discogs | Conductor credits. |
| `REMIXER` | R/W | Discogs | Remix credits. |
| `MIXER` | R/W | Discogs | Mixed-by credits. |
| `PRODUCER` | R/W | Discogs | Producer credits. |
| `ENGINEER` | R/W | Discogs | Recorded-by and engineer credits. |
| `PERSONNEL` | R/W | Discogs | Every other credited person as `Name - Role`. |

## Catalogue number and IDs

| Tag | Access | Source | Rule | What it is | Related to |
|---|---|---|---|---|---|
| `CATALOGNUMBER` | R/O | Discogs | leads on every assignment ([0119](adr/0119-catalogue-number-has-no-override.md)) | The release's catalogue number; `none` when it has none. Must not be empty. | Part of `VERSION`. The spellings `CATALOG NUMBER`, `CATALOG_NUMBER` and `CATALOGNO` are read, and removed when `CATALOGNUMBER` is written. There is no override. |
| `DISCOGS_RELEASE_ID` | R/O | Discogs (set by choosing a release) | set by the Discogs dialog only | The Discogs release the album is tied to. | Everything in [Written by the Discogs tags step](#written-by-the-discogs-tags-step) and [Discogs families](#discogs-families) is computed from it. Without it the step is skipped. |
| `MUSICBRAINZ_ALBUMID` | R/W via dialog | Manual | see [Album settings](#album-settings-you-edit) | The MusicBrainz release ID. | Root of the [MusicBrainz tags](#musicbrainz). |

## Written by the Discogs tags step

The Discogs tags step ([ADR 0036](adr/0036-standalone-pipeline-package.md), [0054](adr/0054-album-status-and-steps-consolidated.md)) owns these on every run and after an assignment ([0043](adr/0043-assignment-refreshes-the-discogs-tags.md)). All are read-only. `tests/test_tag_contract.py` keeps this list in line with the code.

| Tag | Source | What it is | Related to |
|---|---|---|---|
| `VERSION` | Discogs + you + `drcalc` | The version string, for example `2020 DR07 CD (Deluxe) (CAT-1)`. | Built from release year, `ALBUM_DR`, `ALBUM_FORMAT`, `ALBUM_EDITION`, `CATALOGNUMBER`; parts without a value are left out. |
| `DATE`, `YEAR`, `RELEASEDATE` | Discogs | Year of this release. | `ALBUM_RELEASE_YEAR`. |
| `ORIGINALDATE`, `ORIGINALRELEASEDATE`, `ORIGINAL DATE`, `ORIGINAL YEAR` | Discogs master | Year of the first release (master). | `ALBUM_MASTER_YEAR`. |
| `ALBUM_MASTER_TITLE` | Discogs master | Title of the master release. | Becomes `ALBUM` unless `ALBUM_TITLE_OVERRIDE` is set. |
| `ALBUM_RELEASE_TITLE` | Discogs | Title of this release. | Used for `ALBUM` when the release has no master. |
| `ORIGINAL_TITLE` | Discogs master | Master title kept for tools that want the original. | `ALBUM_MASTER_TITLE`. |
| `ALBUM_MASTER_YEAR` | Discogs master | Year of the master release. | Original-date tags. |
| `ALBUM_RELEASE_YEAR` | Discogs | Year of this release; removed when there is none. | `DATE`, `YEAR`, `RELEASEDATE`. |
| `ALBUM_MAX_RESOLUTION` | Files | Highest sample rate in the album, for example `96kHz`; `44.1kHz` when unknown. | Computed from the audio. |
| `ALBUM_RELEASE_COUNTRY` | Discogs | Country of release. | `DISCOGS_ALBUM_RELEASECOUNTRY`. |
| `ALBUM_RELEASE_LABEL` | Discogs | First label. | `ALBUM_RELEASE_LABELS`. |
| `ALBUM_RELEASE_LABELS` | Discogs | All labels. | |
| `ALBUM_RELEASE_CATALOGNUMBERS` | Discogs | All catalogue numbers of the release. | `CATALOGNUMBER` is the one that counts. |
| `ALBUM_RELEASE_FORMAT` | Discogs | Format names. | `ALBUM_FORMAT` is the one that counts. |
| `ALBUM_RELEASE_FORMAT_DESCRIPTIONS` | Discogs | Format descriptions, for example `Album`, `Remastered`. | |
| `ALBUM_RELEASE_FORMAT_TEXT` | Discogs | Free text on the format, for example `24 KT Gold Disc`. | |
| `ALBUM_RELEASE_GENRES`, `ALBUM_RELEASE_STYLES` | Discogs | Genres and styles. | `GENRE`, `MOOD` are the player copies. |
| `ALBUM_RELEASE_NOTES` | Discogs | Release notes. | |
| `ALBUM_RELEASE_DATE_FULL` | Discogs | Full release date as Discogs has it. | |
| `ALBUM_RELEASE_DATA_QUALITY` | Discogs | Discogs data quality rating. | |
| `ALBUM_RELEASE_SERIES` | Discogs | Series the release belongs to. | |
| `ALBUM_DR` | `drcalc` | Album dynamic range, mean over all discs. | Copied into `VERSION`; removed when absent. |

A fixed tag that Discogs no longer has a value for is removed from the files on the next run.

## Filled from Discogs by the assignment

The tags the old tagger imported from Discogs, so the assignment writes them too ([ADR 0053](adr/0053-discogs-search-and-assignment-consolidated.md), [0048](adr/0048-reassignment-replaces-what-the-previous-release-filled.md)). They are **filled when empty and never overwritten**, except a value the file's previous Discogs release filled itself: that follows the new release. They are ordinary tags: not listed on the read-only tab, edit them anywhere.

| Tag | Access | Source | What it is |
|---|---|---|---|
| `GENRE` | R/W | Discogs | Genres. |
| `MOOD` | R/W | Discogs | Styles, joined with commas (the old tagger put them here). |
| `LABEL` | R/W | Discogs | Label names. |
| `MEDIA` | R/W | Discogs | Format, for example `CD, Album`. |
| `COUNTRY` | R/W | Discogs | Country of release. |
| `BARCODE` | R/W | Discogs, then MusicBrainz | Barcode. Shown on the MusicBrainz tab. |
| `CATALOG` | R/W | Discogs | Label catalogue numbers (not `CATALOGNUMBER`). |
| `COPYRIGHT` | R/W | Discogs | `℗` and `©` lines from the release's companies. |
| `PUBLISHER` | R/W | Discogs | Published-by companies. |

## Discogs families

Written by the assignment, one set per release, all read-only ([ADR 0053](adr/0053-discogs-search-and-assignment-consolidated.md), [0014](adr/0014-internal-tag-editor.md)). Keys vary with the release, so stale ones are swept by prefix.

| Tag or prefix | Source | What it is |
|---|---|---|
| `DISCOGS_RELEASE_URL` | Discogs | Link to the release. |
| `DISCOGS_MASTER_ID`, `DISCOGS_MASTER_URL` | Discogs | Master release ID (`m123`) and link. |
| `DISCOGS_ARTIST_URL`, `DISCOGS_ALBUMARTIST_URL` | Discogs | Artist links, one per artist. |
| `DISCOGS_ARTIST_LIST` | Discogs | Artist names, comma-joined. |
| `DISCOGS_LABEL_URL` | Discogs | Label links. |
| `DISCOGS_ARTWORK_URL` | Discogs | Link to the release's image page. |
| `DISCOGS_CATALOG_NUMBER` | Discogs | `Label: catno`, one per label. |
| `DISCOGS_ALBUM_RELEASECOUNTRY` | Discogs | Country of release. |
| `DISCOGS_RELEASE_NOTES` | Discogs | Release notes. |
| `DISCOGS_VIDEO_URL` | Discogs | `Title: link`, one per video. |
| `DISCOGS_<ROLE>` | Discogs companies | One tag per company role, for example `DISCOGS_RECORDED_AT`, `DISCOGS_PRESSED_BY`. Names joined with commas. Copyright roles go to `COPYRIGHT`. |
| `ALBUM_COMPANY_<ROLE>` | Discogs | Companies by entity type. |
| `ALBUM_CREDIT_<ROLE>` | Discogs | Album-level credits by role. |
| `ALBUM_IDENT_<TYPE>` | Discogs | Identifiers (barcode, matrix, ...) as `value (description)`. |

## MusicBrainz

Written by the MusicBrainz apply ([ADR 0023](adr/0023-musicbrainz-release-search.md), [0078](adr/0078-musicbrainz-track-assignment-and-import-song-titles.md)). Read-only except the release ID. The names follow what the old tagger wrote; the Picard spelling `MUSICBRAINZ_RELEASEGROUPID` is removed so a file carries one value.

| Tag | Access | Rule | What it is |
|---|---|---|---|
| `MUSICBRAINZ_ALBUMID` | R/W via dialog | replaced on apply | Release ID. See [Album settings](#album-settings-you-edit). |
| `MUSICBRAINZ_ALBUM_URL` | R/O | replaced on apply | Link to the release. |
| `MUSICBRAINZ_RELEASE_GROUPID`, `MUSICBRAINZ_RELEASE_GROUP_URL` | R/O | replaced on apply | Release group ID and link. |
| `MUSICBRAINZ_ALBUMARTISTID`, `MUSICBRAINZ_ALBUMARTIST_URL` | R/O | replaced on apply | Album artist IDs and links. |
| `MUSICBRAINZ_ARTISTID`, `MUSICBRAINZ_ARTIST_URL` | R/O | per track, only when the track matches exactly one MusicBrainz track | Track artist IDs and links. |
| `MUSICBRAINZ_RELEASETRACKID` | R/O | read | Track ID within the release; the key `LYRICS_LANGUAGE` uses. |
| `MUSICBRAINZ_ALBUM_RELEASECOUNTRY` | R/O | fills when empty | Country. |
| `MUSICBRAINZ_ALBUMSTATUS` | R/O | fills when empty | Official, Promotion, ... |
| `MUSICBRAINZ_ALBUMTYPE` | R/O | fills when empty | Album, Single, Live, ... |
| `MUSICBRAINZ_ALBUM_DISAMBIGUATION` | R/O | fills when empty | Disambiguation comment. |
| `BARCODE`, `ASIN` | R/W | fills when empty | Barcode and Amazon ID. Shown on the MusicBrainz tab. |
| `ALBUMARTISTSORT` | R/W | fills when empty | See [Album settings](#album-settings-you-edit). |

## Measured and fetched by the pipeline

One run, one step after another ([ADR 0006](adr/0006-status-model-and-pipeline-steps.md), [0036](adr/0036-standalone-pipeline-package.md)). External tools are found on `PATH`. These tags are read-only: never edit them, rerun the step.

| Step | Tag | Source | What it is | Related to |
|---|---|---|---|---|
| 1. Dynamic range | `DYNAMIC_RANGE` | `drcalc` | Track DR value. | |
| 1. Dynamic range | `ALBUM_DR` | `drcalc` | Album DR, mean over all discs ([0076](adr/0076-staging-album-is-the-top-level-folder.md)). | Copied into `VERSION`. |
| 2. ReplayGain | `REPLAYGAIN_TRACK_GAIN`, `REPLAYGAIN_TRACK_PEAK` | `rsgain` | Track loudness correction and peak. | |
| 2. ReplayGain | `REPLAYGAIN_ALBUM_GAIN`, `REPLAYGAIN_ALBUM_PEAK` | `rsgain` | Album loudness correction and peak. | The step counts as done only with the album gain ([0028](adr/0028-replaygain-skip-needs-album-gain.md)). |
| 3. Fingerprints | `ACOUSTID_FINGERPRINT` | `fpscan` | AcoustID fingerprint of the first 120 s ([0075](adr/0075-fingerprints-with-fpscan.md)). | A file that already has one is skipped. |
| 4. Discogs tags | see [above](#written-by-the-discogs-tags-step) | Discogs | | |
| 5. Lyrics | `LYRICS` | lrclib | Synced LRC when found, else plain text. Optional ([0050](adr/0050-lyrics-are-optional.md)). | See [Track tags](#track-tags). |

## Legacy tags that are removed

Tags an earlier tagger or ripper wrote and Tagwright replaces. They are deleted when credits are written, so a file does not carry two spellings of one fact.

| Tag | Replaced by |
|---|---|
| `PERFORMER`, `PERFORMERYR`, `INVOLVEDPEOPLE`, `INVOLVEDPEOPLEYR` | `PERSONNEL` |
| `DYNAMIC RANGE (DR)`, `DYNAMIC RANGE (R128)`, `ALBUM DYNAMIC RANGE (DR)`, `ALBUM DYNAMIC RANGE (R128)` | `DYNAMIC_RANGE`, `ALBUM_DR` ([0027](adr/0027-legacy-dynamic-range-tags-removed.md)) |
| `WORK`, `PART` | `DISCSUBTITLE` |
| `CATALOGNUMBER_OVERRIDE` | nothing: the override is gone ([0119](adr/0119-catalogue-number-has-no-override.md)) |
| `ALBUM_FORMAT_OVERRIDE` | `ALBUM_FORMAT` ([0097](adr/0097-album-format-is-a-plain-field.md)) |
| `DISCOGS ...` (with a space), `_STATISTICS_*` | `DISCOGS_*`; the ffmpeg statistics are dropped |
| `RETAIL DATE`, `RIP DATE`, `RELEASE TYPE`, `ORGANIZATION`, `ORIGINALYEAR`, `TRACKNUM`, `DISC`, `TRACK`, `ALBUMARTIST2`, `ARTISTS`, `NUMBER_OF_FRAMES`, `NUMBER_OF_BYTES`, `BPS`, `DURATION`, `LENGTH`, `APISEEDS_STATUS`, `GET_LYRICS_STATUS` | nothing |

## Tags nobody here owns

Any other tag (for example `COMMENT`, `ENCODER`) is listed read-only under **Other tags** in the tag editor ([ADR 0057](adr/0057-tag-editor-tabs-and-other-tags.md)) and is never touched by automation.
