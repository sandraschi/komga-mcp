
set windows-shell := ["powershell.exe", "-NoProfile", "-Command"]
default:
    @just --list
sync:
    uv sync
lint:
    uv run ruff check .
fmt:
    uv run ruff check . --fix
    uv run ruff format .
test:
    uv run pytest -q
ci: lint test
    @echo "CI green"
bootstrap:
    uv sync
    uv run --with pre-commit pre-commit install
cua-webapp-test:
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/just/cua-webapp-test.ps1
e2e:
    @echo "e2e: Playwright harness not yet configured (deferred)"
certify: ci
    @echo "certified"
serve:
    uv run python -m komga_mcp.server
mcpb-pack:
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/mcpb-pack.ps1
