# Testing

```bash
uv venv && uv pip install -e ".[dev]"
pytest -q tests
ruff check .
```

| Test file | What it covers |
|---|---|
| `tests/test_server.py` | Pure helpers (query building, sorting, metadata normalisation, HTML stripping) and the IA/Wayback client with mocked HTTP: paging, access restrictions, CDX parsing, snapshot fallback, binary snapshots, availability fallback, TTL cache, backoff retry, transport settings, error brief mapping |
| `tests/test_skills_catalog.py` | Concurrent GitHub skill fetch, TTL cache, canonical `skills/<name>/SKILL.md` layout, shared loader across surfaces |
| `tests/test_skills_extension.py` | Real in-process MCP client negotiating `io.modelcontextprotocol/skills`: `skills/list`, `skills/get`, resources, directory read, legacy tools, telemetry |
| `tests/test_v2_telemetry.py` | Telemetry standard §6 contract in both client eras (identity, traceparent, intent, shape-only queries), protocol surfaces (annotations, versioned error briefs, resources, prompts), opt-out gates every side effect |
| `tests/test_lifecycle_boot.py` | Boot blueprint: `server_first_install`, `package_download`, `mcp_started` fire before the event loop |

The live API smoke (not run in CI) calls `search_items`, `get_item`, `search_inside`,
`get_item_text`, `wayback_history` and `wayback_snapshot` against archive.org.
