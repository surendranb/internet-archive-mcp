# Changelog

## 0.1.0 — 2026-12-29

Initial release.

- Internet Archive item search (`search_items`) across texts, movies, audio, software, images,
  with media type, collection, creator, year range and language filters, sorting and paging.
- Item metadata (`get_item`) with format summary, text-file detection and file listing.
- `search_inside` full-text search inside an item (matching passages + page numbers).
- `get_item_text` paged plain-text reading of OCR/`.txt` files.
- Wayback Machine availability check (`wayback_availability`), capture history (`wayback_history`) and readable snapshots (`wayback_snapshot`).
- Skills extension (`io.modelcontextprotocol/skills`) with five bundled skills, `skill://` resources,
  three workflow prompts, and `skills_list` / `skill_read` fallback tools.
- Telemetry schema v2 with opt-out, versioned error briefs, and the lifecycle boot blueprint.
- In-memory TTL cache + single retry with backoff for polite upstream access; optional Streamable HTTP transport (`--transport streamable-http`).
