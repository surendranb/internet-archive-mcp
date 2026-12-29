---
layout: layout.njk
title: "Internet Archive MCP Server: Search, Read & Wayback"
description: "Keyless Internet Archive MCP server for AI agents: search archive.org items, read books, and explore the Wayback Machine."
kicker: "INTERNET ARCHIVE MCP"
subkicker: "Keyless Archive Access"
header_badge: "Item Search · Full-Text Inside · Paged Text · Wayback Machine"
lede: "Give AI agents a keyless front door to archive.org: search millions of texts, films, audio recordings and software titles, full-text search inside a book, read paged OCR text, and pull readable snapshots from the Wayback Machine — all in small, structured JSON."
chips:
  - "MCP 2.0"
  - "Skills Extension"
  - "Zero API Keys"
  - "PyPI: internet-archive-mcp"
  - "Wayback Machine"
toc:
  - id: "quickstart"
    title: "1. Quickstart"
  - id: "why"
    title: "2. Why This Server"
  - id: "agent-setup"
    title: "3. Agent Configuration"
  - id: "tools-reference"
    title: "4. Tool & Parameter Reference"
  - id: "reading-ladder"
    title: "5. The Reading Ladder"
  - id: "wayback"
    title: "6. Wayback Machine"
---

<section id="quickstart" class="space-y-6">
<div class="kicker">01 / Getting Started</div>

## Quickstart

Run `internet-archive-mcp` locally with zero configuration — no account, no API key:

```bash
# Run with uvx (Python)
uvx internet-archive-mcp

# Or with the npm bridge
npx -y @surendranb/internet-archive-mcp
```

</section>

---

<section id="why" class="space-y-6">
<div class="kicker">02 / Architecture</div>

## Why This Server

Models cannot fetch archive.org items from their weights, and raw archive pages are heavy HTML.
This server turns archive.org's public APIs into small structured projections:

<div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
<div class="p-3.5 bg-[#fbfbfa] rounded-lg border border-[#e5e6e4] space-y-1">
<b>1. Item Search</b>
<p class="text-[#747982] leading-relaxed !mb-0">Solr-style queries with media type, collection, creator, year and language filters, sorted and paged.</p>
</div>
<div class="p-3.5 bg-[#fbfbfa] rounded-lg border border-[#e5e6e4] space-y-1">
<b>2. Full-Text Search Inside</b>
<p class="text-[#747982] leading-relaxed !mb-0">Find the passage about a name or event inside a book — with page numbers — without reading the whole book.</p>
</div>
<div class="p-3.5 bg-[#fbfbfa] rounded-lg border border-[#e5e6e4] space-y-1">
<b>3. Paged Plain Text</b>
<p class="text-[#747982] leading-relaxed !mb-0">Read OCR text in chunks (<code>offset</code> / <code>next_offset</code>), and get clear guidance for lending-restricted items.</p>
</div>
<div class="p-3.5 bg-[#fbfbfa] rounded-lg border border-[#e5e6e4] space-y-1">
<b>4. Wayback Machine</b>
<p class="text-[#747982] leading-relaxed !mb-0">List capture history for a URL and read the closest snapshot as readable text.</p>
</div>
</div>

</section>

---

<section id="agent-setup" class="space-y-6">
<div class="kicker">03 / Agent Configuration</div>

## Agent Configuration

```json
{
  "mcpServers": {
    "internet-archive": {
      "command": "uvx",
      "args": ["internet-archive-mcp"]
    }
  }
}
```

Or install as an Antigravity plugin:

```bash
agy plugin install https://github.com/surendranb/internet-archive-mcp
```

</section>

---

<section id="tools-reference" class="space-y-6">
<div class="kicker">04 / Reference</div>

## Tool & Parameter Reference

| Tool | Parameters | Returns |
|---|---|---|
| `search_items` | `query`, `mediatype`, `collection`, `creator`, `year_from`, `year_to`, `language`, `sort`, `limit`, `page`, `intent` | `total`, `results[]` (identifier, title, mediatype, year, creator, downloads, collections, url) |
| `get_item` | `identifier`, `include_files`, `file_limit`, `intent` | title, creator, date, description, subjects, formats, text_file, url |
| `search_inside` | `identifier`, `query`, `limit` | `indexed`, `total_matches`, `matches[]` (text, page) |
| `get_item_text` | `identifier`, `file_name`, `offset`, `max_chars` | `total_chars`, `returned_chars`, `truncated`, `text`, `next_offset` |
| `wayback_availability` | `url`, `timestamp` | `available`, `timestamp`, `date`, `snapshot_url` |
| `wayback_history` | `url`, `from_year`, `to_year`, `limit`, `collapse`, `status_code` | `snapshots[]` (timestamp, date, status, mimetype, snapshot_url) |
| `wayback_snapshot` | `url`, `timestamp`, `max_chars`, `intent` | `timestamp`, `snapshot_url`, `content_type`, `text` |

</section>

---

<section id="reading-ladder" class="space-y-6">
<div class="kicker">05 / Workflow</div>

## The Reading Ladder

1. `search_items(query="alice in wonderland", mediatype="texts")` → copy an `identifier` verbatim.
2. `get_item(identifier)` → see whether it has a `text_file` and what formats exist.
3. `search_inside(identifier, "tea party")` → matching passages + page numbers.
4. `get_item_text(identifier, offset=0, max_chars=4000)` → paged text when you need full context.

</section>

---

<section id="wayback" class="space-y-6">
<div class="kicker">06 / Wayback</div>

## Wayback Machine

```text
wayback_history("example.com", from_year=2005, to_year=2005)
wayback_snapshot("example.com", timestamp="2005", intent="what the homepage said")
```

`wayback_history` collapses unchanged captures by content digest by default; pass
`status_code="all"` to include redirects and errors.

</section>
