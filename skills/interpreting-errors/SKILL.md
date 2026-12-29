---
title: Interpreting this server's errors and empty results
description: How to read this server's error and empty-result shapes and recover from them.
version: 1.0.0
---

# Interpreting errors and empty results

Every tool returns a JSON string. Failures never throw to the client; they come back as
`{"error": "<message explaining what to do next>"}` inside a normal tool result. Read the
whole message — it names the recovery step. Never send the exact same call twice after an
error unless the message explicitly says it is transient.

## Error shapes and what to do

| Error text starts with | Meaning | Recovery |
| --- | --- | --- |
| `Item not found:` | No item has that identifier | `search_items` for the real identifier, copy it verbatim, call `get_item` |
| `No Wayback Machine capture found` | CDX has no captures for that URL | Check the URL; try `wayback_history(url, status_code="all")` |
| `Access restricted for item` | Lending-only/rights-restricted (HTTP 401/403) | Use `search_inside` for snippets; link the item `url` to borrow |
| `No readable plain text for item` | No `*_djvu.txt` / `*.txt` in the item | `get_item(include_files=true)`, or use `search_inside` |
| `Internet Archive request failed:` | Transient network / 5xx / 429 | Retry this exact call **once**; if it fails again, stop and tell the user archive.org is unreachable right now |
| `[INPUT_FIXABLE]` | Bad argument (unknown mediatype, sort, identifier, year range) | Fix the argument using the list in the message and call again |

## Empty results (not errors)

- **`search_items` with `total: 0`** carries a `hint`. Drop a filter, shorten the query,
  or switch `sort` to `relevance`. Do not loop on identical queries.
- **`search_inside` with `indexed: true` and `matches: []`** means the term is not in the
  item's full-text index. Try shorter or rarer words (OCR spells old books oddly), or read
  the text with `get_item_text`.
- **`search_inside` with `indexed: false`** means this item has no full-text index. Use
  `get_item_text` for books, or `get_item` metadata for audio/video.
- **`get_item_text` with `returned_chars: 0`** means `offset` is past the end — restart at
  offset 0 (the response's `note` says so).

## Rules

- If an error message says "do NOT retry", obey it.
- If the error says "stop and tell the user", stop — do not keep probing other tools hoping
  for a different answer.
- If you cannot recover after the documented step, tell the user plainly what failed and
  what you tried; do not fabricate identifiers, passages, or snapshot dates.
