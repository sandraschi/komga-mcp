# komga-mcp AGENTS

Komga bridge quick-ref. Full rules: mcp-central-docs/standards/AGENT_PROTOCOLS.md.

- Run: `uv run python -m komga_mcp.server --port 11187` (HTTP) or `--stdio`
- Webapp: `webapp/frontend` (bun + Vite, ports 11187/11188)
- Tools: komga_library_tool / komga_series_tool / komga_books_tool /
  komga_users_tool / komga_system_tool / komga_shutdown / show_komga_status_prefab
- REST: /api/health /api/status /api/tools /api/skills /api/capabilities
  /api/llm/* /api/chat /api/shutdown /api/v1/diagnostics, MCP /mcp
- Session bootstrap: probe /api/health, then komga_library_tool(list);
  flow libraries -> series -> books; end of work: CHANGELOG + just ci
