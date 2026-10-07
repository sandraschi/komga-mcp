# Tools — komga-mcp

Portmanteau pattern — all operations via `operation` discriminator, pagination `limit`/`offset` + `has_more`, dialogic `message`.

| Tool | Operations | Params | Returns |
|------|------------|--------|---------|
| `komga_library` | `list`, `get` | `library_id?`, `limit`=50, `offset`=0 | `{items, has_more, total}` |
| `komga_series` | `list`, `search`, `get` | `series_id?`, `query?`, `library_id?`, `limit`, `offset` | paginated series |
| `komga_books` | `list`, `get`, `mark_progress` | `book_id?`, `series_id?`, `progress?` | books + progress |
| `komga_users` | `list`, `get` | `user_id?` | users |
| `komga_system` | `status` | — | `{status, version}` mock/live |
| `komga_shutdown` | — | `reason?` | graceful daemon stop (destructive) |
| `show_komga_status_prefab` | — | — | `ToolResult` with `PrefabApp` (MOCK badge) |
| prompt `komga_guide` | `topic?` | — | usage text with real op names |
| resource `komga://status` | — | — | JSON status snapshot |

REST: `GET /api/health /api/status /api/tools /api/skills /api/capabilities
/api/llm/discover /api/llm/providers /api/llm/models /api/llm/onboarding
/api/v1/diagnostics`, `POST /api/chat /api/llm/chat /api/shutdown`, MCP `/mcp`.

Examples:
```python
komga_library(operation="list", limit=12, offset=0)
komga_series(operation="search", query="Mock", limit=12)
komga_books(operation="mark_progress", book_id="book-1", progress=0.75)
```

Webapp mirrors tools: Libraries/Series/Books pages call same pagination/filter/sort.

See `src/komga_mcp/tools/komga_tools.py` and `src/komga_mcp/server.py`.
