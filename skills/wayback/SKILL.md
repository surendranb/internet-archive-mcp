---
title: Exploring the Wayback Machine
description: Explore the Wayback Machine: list captures of a URL and read the readable text of a snapshot.
version: 1.0.0
---

# Exploring the Wayback Machine

Three tools cover archived web pages:

| Tool | Parameters | What you get |
| --- | --- | --- |
| `wayback_availability` | `url`, `timestamp`? | `{"available": true, "timestamp", "date", "snapshot_url", "raw_snapshot_url"}` or `{"available": false, "hint"}` |
| `wayback_history` | `url`, `from_year`?, `to_year`?, `limit` (1–100, default 20), `collapse` (`digest` default / `timestamp` / `urlkey` / `none`), `status_code` (`200` default / `all`) | `{"url", "count", "has_more", "snapshots": [{"timestamp", "date", "url", "status", "mimetype", "digest", "length", "snapshot_url"}]}` |
| `wayback_snapshot` | `url`, `timestamp`? (`YYYY`, `YYYYMMDD`, `YYYYMMDDhhmmss`), `max_chars` (500–50000, default 20000), `intent` | `{"timestamp", "date", "snapshot_url", "raw_snapshot_url", "status_code", "content_type", "total_chars"?, "truncated"?, "text"}` |

## When to use which

- Use **`wayback_availability`** for a cheap "is this URL archived?" check; it returns the closest snapshot.
- Use **`wayback_history`** to answer "when did it change?".
  It returns captures in chronological order; `collapse="digest"` (default) collapses
  captures whose content did not change, so you see change points rather than every crawl.
- Use **`wayback_snapshot`** to actually read a capture. Without `timestamp`, it returns
  the most recent capture; with `timestamp`, the closest capture to that moment.

## URL shape

- Pass the full page URL for snapshots (`https://example.com/pricing`). A bare host
  (`example.com`) is treated as `https://example.com`.
- To list sub-pages in history, use a wildcard: `example.com/*` or `example.com/blog/*`.
- Snapshots are converted from archived HTML to readable text. Status codes other than
  200 are captured too — pass `status_code="all"` to see redirects and errors.

## Practical rules

- `wayback_snapshot` returns text plus `total_chars`. If `truncated` is true, raise
  `max_chars` (up to 50000) or fetch the `snapshot_url` for the full page.
- Binary content (PDF, video, image) returns no extracted text — use `snapshot_url`.
- Always cite the snapshot `date`/`timestamp` and `snapshot_url` (or the `raw_snapshot_url`)
  when quoting an archived page; "as of <date>" matters.
- If `wayback_history` finds no captures (error with `ia-no-snapshot`), check the URL
  spelling and try `status_code="all"` before concluding nothing was archived.
- The Wayback Machine can be slow or briefly unavailable (HTTP 503/429). Retry once,
  then tell the user it is transiently unavailable rather than guessing.
