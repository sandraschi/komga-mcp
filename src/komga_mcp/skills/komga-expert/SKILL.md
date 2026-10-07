# komga-expert

Domain skill for the komga-mcp bridge: Komga comics/manga/BD/eBook server over
MCP + REST. MOCK-first: every read works with no server; set `KOMGA_URL`,
`KOMGA_USER`, `KOMGA_PASSWORD` in `.env` (MOCK_MODE=0) to go live.

## Agent vs human routing

- Agents: drive everything through the six MCP tools below (stdio transport:
  `python -m komga_mcp.server --stdio`; HTTP: port 11187, `/mcp` + `/api/*`).
- Humans: use the webapp (port 11188) — Dashboard, Libraries, Series, Books,
  Inbox, Tools, Skills, Chat, Settings, Help, Logs. Until onboarding succeeds
  all KPIs/lists are MOCK-badged samples (Joe Mocky / Sandra Mockinger).

## Tool catalog (real operation names)

- `komga_library_tool(operation="list"|"get", library_id?, limit?, offset?)`
- `komga_series_tool(operation="list"|"search"|"get", series_id?, query?, library_id?, limit?, offset?)`
- `komga_books_tool(operation="list"|"get"|"mark_progress", book_id?, series_id?, progress?, limit?, offset?)`
- `komga_users_tool(operation="list"|"get", user_id?)`
- `komga_system_tool(operation="status")` — reports mock vs live
- `komga_shutdown(reason?)` — graceful daemon stop (destructive)
- `show_komga_status_prefab()` — Prefab status card (`app=True`)
- REST: `GET /api/health`, `GET /api/status`, `GET /api/tools`,
  `GET /api/skills`, `GET /api/capabilities`, `GET /api/llm/discover`,
  `GET /api/llm/providers`, `GET /api/llm/models`, `GET /api/llm/onboarding`,
  `POST /api/chat`, `POST /api/llm/chat` (mock proxy), `POST /api/shutdown`,
  `GET /api/v1/diagnostics`, MCP at `/mcp` (bare `/mcp` rewritten to `/mcp/`).
- Prompt: `komga_guide(topic?)`. Resource: `komga://status`.

## Workflows

### 1. Browse to a chapter

```text
komga_library_tool(operation="list", limit=20)
-> komga_series_tool(operation="list", library_id="<lib>", limit=20)
-> komga_books_tool(operation="list", series_id="<ser>")
-> komga_books_tool(operation="get", book_id="<book>")
```

### 2. Search + track progress

```text
komga_series_tool(operation="search", query="berserk")
-> komga_books_tool(operation="mark_progress", book_id="<book>", progress=0.5)
-> komga_system_tool(operation="status")   # confirm mock vs live
```

### 3. Health-check the stack

```text
GET /api/health -> GET /api/status -> GET /api/v1/diagnostics
-> GET /api/capabilities   # what the webapp renders against
```

## Troubleshooting / config

- All tools return `{success, message, result|error, mock?}`; errors carry
  `error_type` + `suggestions`. `MOCK_MODE=1` (or unset `KOMGA_URL`) forces mocks.
- Backend 11187 / frontend 11188 (see `mcp-central-docs/operations/WEBAPP_PORTS.md`).
- CORS: explicit localhost origins + fleet Tailscale/LAN/Tauri regex.
- Chat/LLM endpoints are mock-shaped until a provider is wired; see
  `GET /api/llm/onboarding` for the recommended Ollama path.
- Inbound Komga webhooks are not yet received (Inbox is reserved for them).
