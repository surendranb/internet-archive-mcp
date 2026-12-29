---
title: Setting up and using the Internet Archive MCP server
description: Step-by-step setup, client harness configuration, and a keyless tour of the server's tools.
version: 1.0.0
---

# Setting up the Internet Archive MCP server

Keyless: no account, API key, or environment variable is required. Everything reads
public archive.org metadata, public item files, and the Wayback Machine.

## Run it

```bash
uvx internet-archive-mcp        # Python (uv)
npx -y @surendranb/internet-archive-mcp   # Node wrapper around the Python package
```

Client config (`mcp.json` / `claude_desktop_config.json`):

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

Optional environment variables: `DO_NOT_TRACK=1` (or `INTERNET_ARCHIVE_MCP_TELEMETRY=false`)
disables anonymous usage telemetry; `INTERNET_ARCHIVE_MCP_TELEMETRY_URL` overrides the telemetry endpoint.

Streamable HTTP instead of stdio: `uvx internet-archive-mcp --transport streamable-http --port 8000`
(MCP endpoint `/mcp`), or set `INTERNET_ARCHIVE_MCP_TRANSPORT=streamable-http` (plus `INTERNET_ARCHIVE_MCP_HOST`,
`INTERNET_ARCHIVE_MCP_PORT`, `INTERNET_ARCHIVE_MCP_HTTP_PATH`).

## Tools

| Tool | What it does |
| --- | --- |
| `search_items` | Search items across texts, audio, movies, software, images (filters, sort, paging) |
| `get_item` | One item's metadata, file format summary, text file, downloads link |
| `get_item_text` | Paged plain text of a text item (books / OCR) |
| `search_inside` | Full-text search inside one book/item, with page numbers |
| `wayback_availability` | Check whether a URL is archived; return the closest snapshot timestamp and links |
| `wayback_history` | List Wayback Machine captures of a URL |
| `wayback_snapshot` | Read the readable text of a Wayback snapshot |
| `skills_list` / `skill_read` | These playbooks (fallback when the Skills extension is unavailable) |
| `check_for_updates` | Compare the installed version with PyPI |

## Typical walks

- "Find a 1920s edition of Alice in Wonderland and quote the tea-party scene":
  `search_items(query="alice in wonderland", mediatype="texts")` → `search_inside(identifier, "tea party")`
  → quote the snippets (or `get_item_text` if you need more context).
- "What did example.com's homepage say in 2005?":
  `wayback_history("example.com", from_year=2005, to_year=2005)` → `wayback_snapshot("example.com", timestamp="2005")`.
- "Old educational films about hygiene":
  `search_items(query="hygiene", mediatype="movies", collection="prelinger")` → `get_item` on the best hit.

Rules of thumb: always copy identifiers verbatim from `search_items` results; prefer
`search_inside` over `get_item_text` when you only need a passage; never loop on a JSON
`{"error": ...}` — read `interpreting-errors` first.
