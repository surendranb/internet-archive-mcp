---
title: Searching the Internet Archive
description: Search the Internet Archive across media types (texts, audio, movies, software, images): filters, collections, sorting, paging, and turning a rough question into a query.
version: 1.0.0
---

# Searching the Internet Archive

The server returns JSON strings; a failed call is an `{"error": ...}` payload inside a
successful tool response. The tools, with their real parameters:

| Tool | Parameters | What you get |
| --- | --- | --- |
| `search_items` | `query`, `mediatype`, `collection`, `creator`, `year_from`, `year_to`, `language`, `sort` (default `downloads`), `limit` (1–50, default 10), `page` (default 1), `intent` | `{"total", "results": [{"identifier", "title", "mediatype", "year"?, "date"?, "creator"?, "downloads"?, "item_size"?, "collections"?, "language"?, "license"?, "url"}]}` |
| `get_item` | `identifier`, `include_files` (default false), `file_limit`, `intent` | Item metadata, format summary, text file, links |

`skills_list` / `skill_read` are for this server's own playbooks — never pass a search
query or identifier to `skill_read`. Use `search_items` / `get_item` for items.

## 1. Turn the question into a query

- **Start broad, then narrow.** Call `search_items(query="<key words>", mediatype="<type>")`.
  Always pass `intent` (a short plain-English goal); it is recorded for diagnostics only.
- **Media types are fixed**: `texts`, `movies`, `audio`, `software`, `image`, `web`, `data`,
  `etree`. Pick the one that matches what the user asked for; omit it only when any kind works.
- **`query` is Solr/Lucene syntax** and is passed through:
  - phrase: `title:"alice in wonderland"`, `"atomic energy"`
  - field: `subject:astronomy`, `title:report`, `creator:"Carl Sagan"`
  - boolean: `radio AND education`, `(film OR movie) NOT trailer`
  - Keep queries simple when unsure: plain keywords work (AND semantics).
- **Prefer filters over keywords for facts**: `mediatype`, `collection`, `creator`,
  `year_from`/`year_to`, `language` (`eng`, `fra`, …).
- **Collections** group related material. Examples: `prelinger` (sponsored films),
  `gutenberg` (Project Gutenberg texts), `classic_tv`, `nasa`, `usgovernment`,
  `americana`, `librivoxaudio`. You do not need to know them in advance — search first and
  look at the `collections` in the results.

## 2. Sort and page

- `sort`: `downloads` (default; popular first), `relevance`, `newest`, `oldest`, `title`,
  `year`, or a raw `"<field> asc|desc"` (e.g. `"date desc"`).
- `limit` is clamped to 1–50; `page` is 1-based. Check `has_more` and `total` before paging.
- Downloads is a popularity proxy, not a quality guarantee. For scholarly or historical
  queries, `relevance` or `oldest` can surface better primary sources.

## 3. When nothing is found

- Empty results return `total: 0` with a `hint`. Do not repeat the identical call.
- Drop one filter at a time (year range first, then collection, then mediatype), try
  synonyms or a shorter query, or set `sort="relevance"`.
- If the Archive truly has nothing, say so plainly — do not invent identifiers.

## 4. From results to the item

Copy the `identifier` verbatim (identifiers are exact, case-sensitive slugs such as
`aliceinwonderlan00carriala`). Then call `get_item(identifier)` — and see the
`item-reading` skill for reading the content.
