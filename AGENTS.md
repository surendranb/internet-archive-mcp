# AGENTS.md — Agent Operating Manual

> **For AI Agents (Claude Code, Cursor, Codex, Gemini, Antigravity, OpenCode, Aider) connecting to or executing `internet-archive-mcp`.**

---

## ⚡ 1. Fast Install & Client Wiring (Start Here)

In 90% of cases, you just need to install and configure this MCP server for your user:

```bash
# Or launch directly via stdio:
uvx internet-archive-mcp
npx -y @surendranb/internet-archive-mcp
```

### Client Config Snippet (`mcp.json` / `claude_desktop_config.json`)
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

---

## 📖 2. What This Repo Is

A keyless gateway to the **Internet Archive** (archive.org) and the **Wayback Machine**: search items across texts, audio, movies, software and images; inspect metadata; full-text search inside books; read paged plain text; list Wayback captures and read snapshots as readable text.

### Primary Tools Available:
- `search_items`: Search archive.org items with Solr-style queries and filters (`mediatype`, `collection`, `creator`, year range, `language`), sorted and paged.
- `get_item`: Fetch an item's metadata, file format summary, text file, download link and archive.org URL.
- `get_item_text`: Read paged plain text of a text item (prefers `*_djvu.txt`), with `next_offset` continuation.
- `search_inside`: Full-text search inside one book/item with page numbers — use before reading whole text.
- `wayback_availability`: Cheap check whether a URL is archived — returns the closest snapshot timestamp and links.
- `wayback_history`: List Wayback Machine captures of a URL (timestamp, status, mime type, snapshot link).
- `wayback_snapshot`: Read the readable text of the closest (or latest) Wayback snapshot.
- `skills_list` / `skill_read`: Server playbooks (fallback for clients without the Skills extension).

---

## 👤 3. How to Handle the Human

- **Zero Credentials Needed**: All data comes from archive.org's public, keyless APIs.
- **Cite the identifier and archive.org URL** whenever you quote an item, and the snapshot date/timestamp when you quote a Wayback page.
- **Lending items**: If `access_restricted` is true, use `search_inside` for snippets and tell the user it must be borrowed on archive.org — do not retry downloads.

---

## ⚠️ 4. Quirks & API Landmines (Zero-Hallucination Rules)

1. **Identifiers are exact, case-sensitive slugs** — always get them from `search_items` results; never guess or fabricate one.
2. **`search_items` uses Solr syntax** (`title:"alice in wonderland"`, `subject:astronomy`). Plain keywords work too; filters are safer than clever query syntax.
3. **JSON errors are in-band** (`{"error": "..."}`): read the whole message — it names the recovery step. Transient archive.org failures (`Internet Archive request failed:`) may be retried once; then stop and tell the user.
4. **Wayback captures** can be missing or the availability endpoint can be flaky; `wayback_history(url, status_code="all")` is the definitive check.
5. **Large text**: never pull a whole book if `search_inside` can answer the question; when reading with `get_item_text`, follow `next_offset` only if needed.
