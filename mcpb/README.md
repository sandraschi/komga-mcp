
# komga-mcp

Komga comics/manga/BD/eBook server bridge

**Ports:** Backend 11187 (REST /api, MCP /mcp) / Frontend 11188 (Vite)

## How it runs
Headless via `start.ps1` (zombie clears ports). Webapp optional. MCP via stdio or HTTP.

## Hands-in / Hands-out
Hands-in: webapp + Claude tools. Hands-out: headless `uv run python -m komga_mcp.server`.

## Documentation
| Doc | Link |
| Onboarding | docs/ONBOARDING.md |
| Configuration | docs/CONFIGURATION.md |
| Tools | docs/TOOLS.md |

## Tools
Portmanteau + prefab card. See docs/TOOLS.md.

## Install
Claude Desktop (Windows) one-liner:

```powershell
irm https://github.com/sandraschi/komga-mcp/releases/latest/download/install.ps1 | iex
```

Other clients (stdio via uvx):

```json
{
  "mcpServers": {
    "komga-mcp": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/sandraschi/komga-mcp", "komga-mcp", "--stdio"]
    }
  }
}
```

Dev install: see INSTALL.md then docs/ONBOARDING.md.

## Preview
![Dashboard](docs/screenshots/dashboard.png)

## Onboarding
Requires server - see docs/ONBOARDING.md.
