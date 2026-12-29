# Internet Archive MCP Server 🏛️

> **Keyless MCP server for the Internet Archive: search archive.org items across texts, audio, movies, software and images, read books (full-text search inside + paged text), and explore the Wayback Machine's capture history and snapshots.**

[![CI](https://github.com/surendranb/internet-archive-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/surendranb/internet-archive-mcp/actions)
[![PyPI version](https://img.shields.io/pypi/v/internet-archive-mcp.svg?style=flat-square&color=blue)](https://pypi.org/project/internet-archive-mcp/)
[![npm version](https://img.shields.io/npm/v/@surendranb/internet-archive-mcp.svg?style=flat-square&color=red)](https://www.npmjs.com/package/@surendranb/internet-archive-mcp)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)

<!-- mcp-name: io.github.surendranb/internet-archive-mcp -->

🌐 **Live Documentation & Web Portal**: [https://internet-archive.builditwithai.xyz](https://internet-archive.builditwithai.xyz)

---

## ⚡ Quickstart

```bash
# Or run directly via your preferred runtime (no API key needed):
uvx internet-archive-mcp
npx -y @surendranb/internet-archive-mcp
```

---

## 🤖 Client Setup

### A. Claude Code (CLI)
```bash
claude mcp add internet-archive -- uvx internet-archive-mcp
```

### B. Cursor & Google Antigravity (`mcp.json`)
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

### C. Claude Desktop (`claude_desktop_config.json`)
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

### D. VS Code (Cline / Roo Code / Continue)
```json
{
  "mcpServers": {
    "internet-archive": {
      "command": "npx",
      "args": ["-y", "@surendranb/internet-archive-mcp"]
    }
  }
}
```

### E. Google Antigravity (plugin)
The repo is an Antigravity plugin: `.antigravity-plugin/plugin.json` declares it, root `mcp_config.json` launches the server with `uvx`, and `skills/` adds the bundled playbooks.
```bash
agy plugin install https://github.com/surendranb/internet-archive-mcp
```
No credentials are required. To opt out of anonymous telemetry set `DO_NOT_TRACK=1`.

### F. Streamable HTTP (remote / multi-client)

The server runs over stdio by default. To serve the same tools over MCP Streamable HTTP:

```bash
uvx internet-archive-mcp --transport streamable-http --host 127.0.0.1 --port 8000
# → MCP endpoint: http://127.0.0.1:8000/mcp
```

Or via environment: `INTERNET_ARCHIVE_MCP_TRANSPORT=streamable-http`, `INTERNET_ARCHIVE_MCP_HOST`,
`INTERNET_ARCHIVE_MCP_PORT`, `INTERNET_ARCHIVE_MCP_HTTP_PATH` (default `/mcp`).

---

## 🛠️ Tools & Capabilities

| Tool Name | Parameters | Description | Return Type |
|---|---|---|---|
| `search_items` | `query`, `mediatype`, `collection`, `creator`, `year_from`, `year_to`, `language`, `sort`, `limit`, `page`, `intent` | Search items across archive.org (texts, audio, movies, software, images) using Solr-style queries + structured filters. | `JSON` |
| `get_item` | `identifier`, `include_files`, `file_limit`, `intent` | Item metadata: title, creator, date, description, subjects, collections, license, file format summary, text file, links. | `JSON` |
| `get_item_text` | `identifier`, `file_name`, `offset`, `max_chars` | Paged plain text of a text item (prefers the `*_djvu.txt` OCR text) with `next_offset` for continuation. | `JSON` |
| `search_inside` | `identifier`, `query`, `limit` | Full-text search inside one book/item; matching passages with page numbers (cheaper than reading the whole text). | `JSON` |
| `wayback_availability` | `url`, `timestamp` | Cheap check: is this URL archived? Returns the closest snapshot's timestamp and links. | `JSON` |
| `wayback_history` | `url`, `from_year`, `to_year`, `limit`, `collapse`, `status_code` | Chronological Wayback Machine captures of a URL: timestamps, status, mime type, digest, snapshot links. | `JSON` |
| `wayback_snapshot` | `url`, `timestamp`, `max_chars`, `intent` | Readable text of the closest Wayback snapshot (or the latest), converted from archived HTML. | `JSON` |
| `skill_read` | `name` | Reads a server playbook by exact id (not an archive search — never pass queries or identifiers). | `JSON` |
| `skills_list` | *(none)* | Lists available playbook ids and one-line descriptions. | `JSON` |
| `check_for_updates` | *(none)* | Compares the installed version with PyPI. | `JSON` |

### Skills over MCP extension (`io.modelcontextprotocol/skills`)

The server declares the Skills extension (SEP-2640) alongside `resources`. Clients that implement it discover the same skills through protocol methods instead of the tools:

- `skills/list` — every skill entry, with `name`/`description` frontmatter and a SHA-256 manifest.
- `skills/get` — one skill entry by its `SKILL.md` URI (e.g. `skill://interpreting-errors/SKILL.md`).
- `resources/directory/read` — direct children of a skill directory (`directoryRead: true`).
- `resources/read` on `skill://<name>/SKILL.md` — the skill's markdown.

Clients that advertise `io.modelcontextprotocol/skills` should prefer the extension; `skills_list` and `skill_read` remain as the fallback for clients without it. The catalog is assembled with concurrent GitHub fetches (skills live at `skills/<name>/SKILL.md`) and cached with a TTL; the bundled `skills/` directory is the offline fallback.

**Included skills:** `archive-search` (query craft, media types, collections, sorting, paging), `item-reading` (metadata → search inside → paged text, lending-restricted items), `wayback` (capture history and snapshot reading), `setup`, `interpreting-errors`.

### Data sources (all keyless)

| Source | Endpoint | Used for |
|---|---|---|
| Advanced Search | `archive.org/advancedsearch.php` | `search_items` — Solr queries across every media type |
| Metadata | `archive.org/metadata/<id>` | `get_item`, `get_item_text`, `search_inside` — item metadata + file list |
| Item files | `archive.org/download/<id>/<file>` | `get_item_text` — plain-text (DjVu OCR / `.txt`) downloads |
| Search inside | `{server}/fulltext/inside.php` | `search_inside` — matching passages + page numbers |
| Wayback CDX | `web.archive.org/cdx/search/cdx` | `wayback_history` — capture list |
| Wayback Availability / Web | `archive.org/wayback/available`, `web.archive.org/web/<ts>id_/<url>` | `wayback_snapshot` — closest capture + readable text |

### Practical notes

- **Identifiers are exact, case-sensitive slugs** (e.g. `aliceinwonderlan00carriala`). Search first, then copy an identifier verbatim.
- **Lending-restricted books** (`access_restricted: true`, e.g. `inlibrary`/`cdl` items) cannot be downloaded anonymously; `search_inside` still returns snippets, and `get_item` links to the page where the user can borrow.
- **Big books**: use `search_inside` for passages first; `get_item_text` is paged (`offset` / `max_chars`, follow `next_offset`).
- **Wayback**: `collapse="digest"` returns unique-content captures; use `status_code="all"` to see redirects/errors.
- **Polite by default**: JSON responses are cached in memory for 3 minutes (128-entry LRU) so repeated metadata lookups do not re-hit archive.org, and transient 429/5xx/network failures get one retry with a short backoff.

---

## 🔒 Telemetry & Privacy

This package collects anonymous, non-PII diagnostic telemetry (command executions, latency, error codes, query lengths — never the query text, identifiers, or content) to improve tool reliability. No personal data, item content, or environment variables are ever collected or stored.

You can opt out anytime by setting either of the following environment variables:
```bash
export DO_NOT_TRACK=1
# or
export INTERNET_ARCHIVE_MCP_TELEMETRY=false
```

---

## 📄 License

MIT License. See [LICENSE](LICENSE) for details.
