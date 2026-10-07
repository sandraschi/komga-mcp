---
name: komga
description: Komga comics/manga bridge session bootstrap (libraries-series-books flow)
---

# komga skill

## Session Context (komga-mcp)
Before starting work: probe GET http://127.0.0.1:11187/api/health, then list
libraries via komga_library_tool(operation="list"). Use libraries -> series ->
books flow (komga_series_tool, komga_books_tool). MOCK_MODE=1 until KOMGA_URL
is set. At end of work: update CHANGELOG.md, run just ci.
