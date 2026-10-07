# Changelog

## 0.1.2 - 2026-10-07
### Added
- Dual transport: `--stdio` / `MCP_TRANSPORT=stdio` (Claude Desktop) + HTTP (webapp); manifest mcp_config now stdio.
- REST: /api/status, /api/skills, /api/capabilities, /api/llm/*, /api/chat, /api/shutdown, /api/v1/diagnostics; bare /mcp rewritten to /mcp/.
- MCP: komga_shutdown tool, komga_guide prompt, komga://status resource, skills provider (skills/komga-expert).
- CORS fleet regex + Tauri origins; parent lifespan composes MCP sub-app lifespan.
- Session injection: .cursorrules/.windsurfrules, copilot-instructions, claude-plugin, opencode + agents skills.
- just bootstrap/cua-webapp-test/e2e/certify; CI pyright + biome gates; ruff T20; pytest asyncio auto.
### Fixed
- Prefab card uses prefab_ui.components + PrefabApp(view=); pyright clean.
- _error() dialogic message key; wrapper docstrings (Return Format + Examples).
- tauri.conf frontendDist -> ../webapp/frontend/dist; .mcpbignore covers webapp/data/env.

## 0.1.1 - 2026-08-31
### Changed
- Webapp: Libraries/Series/Books now paginated (12-16/page), filtered (search), sorted (name/count/newest), grid + list toggle, Pagination (prev/next), total-count + page-indicator, data-testids. 18/24/32 mock items to demo paging.
- Docs: Added PRD.md, expanded TOOLS.md/CONFIGURATION.md/TROUBLESHOOTING.md.

## 0.1.0 - 2026-08-31
- Initial scaffold mock-first — FastMCP 3.4, Starlette, Prefab card, SOTA webapp shell, MCPB 3-4-100, ports 11187/11188, komga/kavita alignment to calibre-mcp comparison memop 2026-08-31.
