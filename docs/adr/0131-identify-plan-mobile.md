# ADR 0131: The identify plan stacks on small screens

- **Status**: Accepted
- **Date**: 2026-12-10
- **Extends**: 0123 (mobile layout), 0128 (identify-by-fingerprint UI)

## Context

The identify dialog's review table (File / Match / Tags to write / Move
to) was built for desktop widths. On a phone (~390px) the four fixed
columns crushed the file path to a few characters per line and the tag
blob — including the multi-kilobyte `ACOUSTID_FINGERPRINT` value — ran
off the right edge, unreadable. This is the same failure class ADR 0123
fixed for the assign-tracks table.

## Decision

- **Below `sm` each file is a stacked block**: the relative path (full
  width, wrapping) with its match badge on the same row, then the human
  tags, then the move target (`→ <path>` or "Stays in place"). The
  desktop table is unchanged.
- **The fingerprint value is hidden from the tag listing** at every
  width: it is still written on apply, but a 3KB base64 blob is neither
  reviewable nor informative in the plan view.

## Consequences

- The identify review — the one dialog a user must actually read before
  writing tags — is legible one-handed on a phone, including the drawer
  album that motivated the fingerprint path.
- The mobile and desktop presentations are duplicate markup over the
  same plan data; they must stay in sync when the plan shape changes.
