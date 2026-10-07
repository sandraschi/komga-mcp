# komga-mcp CLAUDE

Komga comics/manga/BD/eBook server bridge (FastMCP 3.4 + Starlette + Vite).

## Entry points

- `uv run python -m komga_mcp.server --port 11187` — HTTP (REST /api + MCP /mcp)
- `uv run python -m komga_mcp.server --stdio` — stdio (Claude Desktop; also manifest mcp_config)
- `start.ps1` — backend 11187 + frontend 11188 (Vite), zombie-clears ports first
- `just lint / just test / just ci / just certify`

## Standards

- mcp-central-docs: AGENT_PROTOCOLS, TOOL_DESIGN (portmanteau + dialogic
  {success,message}), CORS fleet regex, WEBAPP ports 11187/11188.
- Tests: `uv run pytest -q` (asyncio_mode=auto). Typecheck: pyright src/.

## Key files

- `src/komga_mcp/server.py` — dual transport, REST, CORS, lifespan, prefab card
- `src/komga_mcp/tools/komga_tools.py` — portmanteau ops (mock-first)
- `src/komga_mcp/skills/komga-expert/SKILL.md` — domain skill
- `webapp/frontend/src/App.tsx` — dashboard shell (MOCK-badged until onboarded)
- `docs/ONBOARDING.md`, `docs/CONFIGURATION.md`, `docs/TOOLS.md`
