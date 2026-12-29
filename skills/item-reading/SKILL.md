---
title: Reading an Internet Archive item
description: Read an item's metadata, downloadable files, paged plain text, and full-text search inside a book — including how to handle lending-restricted items.
version: 1.0.0
---

# Reading an Internet Archive item

The tools, with their real parameters:

| Tool | Parameters | What you get |
| --- | --- | --- |
| `get_item` | `identifier`, `include_files` (default false), `file_limit` (default 50), `intent` | `{"identifier", "title", "mediatype", "creator"?, "date"?, "description"?, "subjects"?, "collections"?, "license"?, "files_count", "formats", "text_file", "url", "download_url", "files"?}` |
| `search_inside` | `identifier`, `query`, `limit` (1–50, default 10) | `{"indexed", "total_matches", "matches": [{"text", "page"}], "details_url"}` |
| `get_item_text` | `identifier`, `file_name`?, `offset` (default 0), `max_chars` (500–40000, default 20000) | `{"file", "total_chars", "offset", "returned_chars", "truncated", "text", "next_offset"?}` |

## Ladder: metadata → search inside → paged text

1. **`get_item(identifier)`** first. It is one cheap call and tells you whether the item
   has a `text_file` at all (audio, film and software items usually do not).
2. For books with text, **`search_inside(identifier, query)`** is the cheapest way to
   reach the passage you need: it returns matching snippets with page numbers from the
   item's full-text index. Use short, distinctive terms (a name, a date, a phrase).
3. If `search_inside` is not indexed or returns nothing useful, read the text with
   **`get_item_text(identifier)`**. The response is paged: if `truncated` is true, call
   again with `offset=next_offset` (do not re-fetch from 0 for every question). Prefer
   small `max_chars` (a few thousand) when scanning for a section, larger when quoting.
4. Only if needed, list files with **`get_item(include_files=true)`** and pick an
   explicit text file with `get_item_text(identifier, file_name="...")`.

## Identifiers

- Identifiers are exact, case-sensitive slugs (`aliceinwonderlan00carriala`). A
  `https://archive.org/details/<id>` URL is also accepted. If `get_item` says not found,
  call `search_items` — never guess another identifier.

## Lending / restricted items

Some modern books are lending-library items (`access_restricted: true`, often in the
`cdl`/`inlibrary` collections). Their files can return 401/403.

- Do **not** retry `get_item_text` on a restricted item.
- Use `search_inside(identifier, query)` for snippets and page numbers; that usually works.
- Tell the user the item is borrow-only and link the `url` where they can borrow it with an
  Internet Archive account.

## Limits

- `get_item_text` returns `total_chars`; do not try to read an entire 400-page book into
  context. Read a chunk, note `next_offset`, and only continue if the user needs more.
- Binary items (PDF scans without OCR text, audio, video) have no text to extract; say so
  and give the item's `url` instead.
