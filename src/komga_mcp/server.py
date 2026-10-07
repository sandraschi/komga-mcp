"""komga-mcp server: dual-transport FastMCP (stdio for Claude Desktop,
HTTP+REST for the webapp) with fleet-standard CORS and lifespan wiring."""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any, Literal

from fastmcp import FastMCP
from pydantic import Field
from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

from .tools.komga_tools import komga_books, komga_library, komga_series, komga_system, komga_users

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("komga_mcp")

START_TIME = time.monotonic()
VERSION = "0.1.2"
BACKEND_DEFAULT_PORT = int(os.getenv("MCP_PORT", os.getenv("BACKEND_PORT", "11187")))

FLEET_ORIGIN_REGEX = (
    r"https?://(?:[a-zA-Z0-9-]+\.ts\.net|.*?\.tail-[a-f0-9]+\.ts\.net"
    r"|tauri\.localhost|localhost|127\.0\.0\.1|192\.168\.\d{1,3}\.\d{1,3}"
    r"|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|100\.\d{1,3}\.\d{1,3}\.\d{1,3})(?::\d+)?$"
    r"|^tauri://localhost$"
)


@asynccontextmanager
async def server_lifespan(_mcp_instance: FastMCP):  # type: ignore[no-untyped-def]
    """FastMCP lifespan hook: startup probe (env/config, no network) + shutdown.

    ## Return Format
    Async context manager yielding control to the running server.
    ## Examples
    Wired via ``FastMCP("komga-mcp", lifespan=server_lifespan)``.
    """
    log = logging.getLogger("komga_mcp.lifespan")
    log.info(
        "lifespan: starting (MOCK_MODE=%s KOMGA_URL=%s)",
        os.getenv("MOCK_MODE", "1"),
        "set" if os.getenv("KOMGA_URL") else "unset",
    )
    yield
    log.info("lifespan: shutdown complete")


mcp = FastMCP("komga-mcp", lifespan=server_lifespan)

_SKILLS_ROOT = Path(__file__).resolve().parent / "skills"
if _SKILLS_ROOT.is_dir():
    from fastmcp.server.providers.skills import SkillsDirectoryProvider

    mcp.add_provider(SkillsDirectoryProvider(roots=[_SKILLS_ROOT]))
    logger.info("SkillsDirectoryProvider registered: %s", _SKILLS_ROOT)
else:
    logger.warning("Bundled skills directory missing: %s", _SKILLS_ROOT)


@mcp.tool(annotations={"readOnlyHint": True})
async def komga_library_tool(
    operation: Annotated[Literal["list", "get"], Field(description="Operation: list | get")] = "list",
    library_id: Annotated[str | None, Field(description="Library ID for get")] = None,
    limit: Annotated[int, Field(description="Pagination limit", ge=1, le=100)] = 50,
    offset: Annotated[int, Field(description="Offset")] = 0,
) -> dict[str, Any]:
    """List or fetch Komga libraries with pagination.

    ## Return Format
    {"success": bool, "message": str, "result": {"items": list, "has_more": bool, "total": int}}
    ## Examples
    komga_library_tool(operation="list", limit=20)
    komga_library_tool(operation="get", library_id="lib-mock-1")
    """
    return await komga_library(operation, library_id, limit, offset)


@mcp.tool(annotations={"readOnlyHint": True})
async def komga_series_tool(
    operation: Annotated[
        Literal["list", "search", "get"], Field(description="Operation: list | search | get")
    ] = "list",
    series_id: Annotated[str | None, Field(description="Series ID for get")] = None,
    query: Annotated[str | None, Field(description="Search text for search")] = None,
    library_id: Annotated[str | None, Field(description="Filter by library ID")] = None,
    limit: Annotated[int, Field(description="Pagination limit", ge=1, le=100)] = 50,
    offset: Annotated[int, Field(description="Offset")] = 0,
) -> dict[str, Any]:
    """Browse, search, or fetch Komga series.

    ## Return Format
    {"success": bool, "message": str, "result": {"items": list, "has_more": bool}}
    ## Examples
    komga_series_tool(operation="list", limit=20)
    komga_series_tool(operation="search", query="Mock")
    """
    return await komga_series(operation, series_id, query, library_id, limit, offset)


@mcp.tool(annotations={})
async def komga_books_tool(
    operation: Annotated[
        Literal["list", "get", "mark_progress"], Field(description="Operation: list | get | mark_progress")
    ] = "list",
    book_id: Annotated[str | None, Field(description="Book ID for get/mark_progress")] = None,
    series_id: Annotated[str | None, Field(description="Filter by series ID")] = None,
    progress: Annotated[float | None, Field(description="Progress 0..1 for mark_progress", ge=0, le=1)] = None,
    limit: Annotated[int, Field(description="Pagination limit", ge=1, le=100)] = 50,
    offset: Annotated[int, Field(description="Offset")] = 0,
) -> dict[str, Any]:
    """List/fetch books and mark read progress.

    ## Return Format
    {"success": bool, "message": str, "result": dict}
    ## Examples
    komga_books_tool(operation="list", series_id="ser-1")
    komga_books_tool(operation="mark_progress", book_id="book-1", progress=0.5)
    """
    return await komga_books(operation, book_id, series_id, progress, limit, offset)


@mcp.tool(annotations={"readOnlyHint": True})
async def komga_users_tool(
    operation: Annotated[Literal["list", "get"], Field(description="Operation: list | get")] = "list",
    user_id: Annotated[str | None, Field(description="User ID for get")] = None,
) -> dict[str, Any]:
    """List or fetch Komga users.

    ## Return Format
    {"success": bool, "message": str, "result": {"items": list}}
    ## Examples
    komga_users_tool(operation="list")
    """
    return await komga_users(operation, user_id)


@mcp.tool(annotations={"readOnlyHint": True})
async def komga_system_tool(
    operation: Annotated[Literal["status"], Field(description="Operation: status")] = "status",
) -> dict[str, Any]:
    """Komga system status and health.

    ## Return Format
    {"success": bool, "message": str, "result": {"status": str, "version": str}}
    ## Examples
    komga_system_tool(operation="status")
    """
    return await komga_system(operation)


@mcp.tool(annotations={"destructiveHint": True})
async def komga_shutdown(
    reason: Annotated[str, Field(description="Why the server is stopping")] = "agent request",
) -> dict[str, Any]:
    """Stop the komga-mcp HTTP daemon gracefully (lets flows checkpoint).

    ## Return Format
    {"success": bool, "message": str}
    ## Examples
    komga_shutdown(reason="restart for update")
    """
    logger.warning("komga_shutdown via MCP tool: %s", reason)

    async def _exit() -> None:
        await asyncio.sleep(0.5)
        os._exit(0)

    asyncio.create_task(_exit())
    return {"success": True, "message": f"komga-mcp shutting down ({reason})"}


@mcp.tool(app=True)
async def show_komga_status_prefab() -> Any:
    """Show Komga status as a rich Prefab card.

    ## Return Format
    ToolResult with Prefab UI plus a short text summary for the model.
    ## Examples
    show_komga_status_prefab()
    """
    from fastmcp.tools import ToolResult
    from prefab_ui.app import PrefabApp
    from prefab_ui.components import Card, CardContent, CardHeader, CardTitle, Text

    data = await komga_system("status")
    with Card(css_class="max-w-lg") as view:
        with CardHeader():
            CardTitle("Komga Status")
        with CardContent():
            Text(str(data.get("message", "")), css_class="text-sm opacity-90")
            Text("MOCK mode — set KOMGA_URL to go live.", css_class="text-sm opacity-70")
    return ToolResult(content=str(data), structured_content=PrefabApp(view=view, title="Komga Status"))


@mcp.prompt()
def komga_guide(topic: str = "overview") -> str:
    """Komga bridge usage guide (libraries -> series -> books -> progress).

    ## Return Format
    str prompt text naming real tool operations.
    ## Examples
    komga_guide(topic="read-progress")
    """
    return (
        f"komga-mcp guide ({topic}): use komga_library_tool(operation='list') to pick a "
        "library, komga_series_tool(operation='search', query=...) to find a series, "
        "komga_books_tool(operation='list', series_id=...) for chapters, then "
        "komga_books_tool(operation='mark_progress', book_id=..., progress=0..1). "
        "komga_system_tool(operation='status') reports MOCK vs live."
    )


@mcp.resource("komga://status")
async def komga_status_resource() -> str:
    """Live status snapshot (MOCK vs live, version).

    ## Return Format
    JSON str with {status, version, mock}.
    """
    import json

    data = await komga_system("status")
    result = data.get("result", {}) if isinstance(data, dict) else {}
    return json.dumps(
        {
            "status": result.get("status", "unknown"),
            "version": result.get("version", "?"),
            "mock": bool(data.get("mock", True)),
        }
    )


async def health(request: Any) -> JSONResponse:
    """Liveness probe.

    ## Return Format
    200 {"status": "ok", ...}.
    """
    return JSONResponse(
        {"status": "ok", "service": "komga-mcp", "version": VERSION, "mock": os.getenv("MOCK_MODE", "1") == "1"}
    )


async def status(request: Any) -> JSONResponse:
    """Richer status: uptime, tool count, mock flag.

    ## Return Format
    200 {"status": "ok", "uptime_seconds": int, "tool_count": int, "mock": bool}.
    """
    try:
        tools = await mcp.list_tools()
        names = sorted(t.name for t in tools)
    except Exception:
        names = []
    return JSONResponse(
        {
            "status": "ok",
            "service": "komga-mcp",
            "version": VERSION,
            "uptime_seconds": int(time.monotonic() - START_TIME),
            "tool_count": len(names),
            "mock": os.getenv("MOCK_MODE", "1") == "1",
        }
    )


async def tools_list(request: Any) -> JSONResponse:
    """Registered MCP tool names.

    ## Return Format
    200 {"tools": [str]}.
    """
    try:
        tools = await mcp.list_tools()
        return JSONResponse({"tools": sorted(t.name for t in tools)})
    except Exception:
        return JSONResponse({"tools": []})


async def skills_list(request: Any) -> JSONResponse:
    """Bundled skill inventory (id + relative path).

    ## Return Format
    200 {"skills": [{"id": str, "path": str}]}.
    """
    skills: list[dict[str, str]] = []
    for path in sorted(_SKILLS_ROOT.rglob("SKILL.md")) if _SKILLS_ROOT.is_dir() else []:
        skills.append(
            {"id": path.parent.name, "path": str(path.relative_to(Path(__file__).resolve().parent.parent.parent))}
        )
    return JSONResponse({"skills": skills})


async def capabilities(request: Any) -> JSONResponse:
    """Fleet capabilities contract for the webapp.

    ## Return Format
    200 {"name","version","transports","rest","tools","features"}.
    """
    try:
        tools = await mcp.list_tools()
        names = sorted(t.name for t in tools)
    except Exception:
        names = []
    mock = os.getenv("MOCK_MODE", "1") == "1"
    return JSONResponse(
        {
            "name": "komga-mcp",
            "version": VERSION,
            "transports": ["stdio", "http"],
            "rest": {"health": "/api/health", "mcp": "/mcp"},
            "tools": names,
            "features": {
                "skills": _SKILLS_ROOT.is_dir(),
                "prompts": True,
                "prefab": True,
                "shutdown": True,
                "webhooks": False,
                "mock": mock,
            },
        }
    )


async def _probe_llm(url: str) -> bool:
    try:
        import httpx

        async with httpx.AsyncClient(timeout=2.0) as client:
            r = await client.get(url)
            return r.status_code < 500
    except Exception:
        return False


async def llm_discover(request: Any) -> JSONResponse:
    """Probe local LLM providers (Ollama :11434, LM Studio :1234).

    ## Return Format
    200 {"providers": [{"id","url","detected"}]}.
    """
    ollama = await _probe_llm("http://127.0.0.1:11434/api/tags")
    lmstudio = await _probe_llm("http://127.0.0.1:1234/v1/models")
    return JSONResponse(
        {
            "providers": [
                {"id": "ollama", "url": "http://localhost:11434", "detected": ollama},
                {"id": "lmstudio", "url": "http://localhost:1234", "detected": lmstudio},
            ]
        }
    )


async def llm_providers(request: Any) -> JSONResponse:
    """Provider registry: local detected flags + cloud configured flags (no key bytes).

    ## Return Format
    200 {"providers": [...]}.
    """
    resp = await llm_discover(request)
    import json as _json

    body = _json.loads(bytes(resp.body).decode())
    providers = body["providers"] + [
        {"id": "openai", "configured": bool(os.getenv("OPENAI_API_KEY")), "local": False},
        {"id": "anthropic", "configured": bool(os.getenv("ANTHROPIC_API_KEY")), "local": False},
    ]
    return JSONResponse({"providers": providers})


async def llm_models(request: Any) -> JSONResponse:
    """Curated model fallback per provider (live listing needs a keyed/probed host).

    ## Return Format
    200 {"models": {provider: [str]}}.
    """
    return JSONResponse(
        {
            "models": {
                "ollama": ["llama3", "llama3.2"],
                "lmstudio": ["local-model"],
                "openai": ["gpt-4o-mini"],
                "anthropic": ["claude-haiku-4-5"],
            }
        }
    )


async def llm_onboarding(request: Any) -> JSONResponse:
    """Fresh-install starter facts + recommended path.

    ## Return Format
    200 {"facts": [...], "recommended": str}.
    """
    return JSONResponse(
        {
            "facts": [
                "komga-mcp ships MOCK-first: libraries/series/books work with no server.",
                "Set KOMGA_URL + KOMGA_USER + KOMGA_PASSWORD in .env to go live.",
                "Free local chat: install Ollama, then pick provider ollama/model llama3 in Settings.",
            ],
            "recommended": "ollama/llama3",
        }
    )


async def chat(request: Any) -> JSONResponse:
    """Mock chat completion (skill-first shape; real LLM proxy is POST /api/llm/chat).

    ## Return Format
    200 {"reply": str, "mock": true}.
    """
    try:
        body = await request.json()
    except Exception:
        body = {}
    msgs = body.get("messages") or ([{"content": body.get("message", "")}] if body.get("message") else [])
    last = (msgs[-1].get("content", "") if msgs else "")[:200]
    return JSONResponse({"reply": f"(MOCK) Ask via libraries -> series -> books. You said: {last}", "mock": True})


async def llm_chat(request: Any) -> JSONResponse:
    """Backend chat proxy (mock until a provider is configured).

    ## Return Format
    200 {"reply": str, "provider": str, "mock": bool}.
    """
    resp = await chat(request)
    import json as _json

    body = _json.loads(bytes(resp.body).decode())
    body.update({"provider": "mock", "mock": True})
    return JSONResponse(body)


async def shutdown(request: Any) -> JSONResponse:
    """Orderly exit for the fleet launcher (respond 200, exit after 500 ms).

    ## Return Format
    200 {"status": "shutting_down"}.
    """
    logger.warning("POST /api/shutdown: orderly exit in 500 ms")

    async def _exit() -> None:
        await asyncio.sleep(0.5)
        os._exit(0)

    asyncio.create_task(_exit())
    return JSONResponse({"status": "shutting_down"})


async def diagnostics(request: Any) -> JSONResponse:
    """Full diagnostics: tool list, system info, errors (CUA-NSIS smoke).

    ## Return Format
    200 {"tools","system","errors"}.
    """
    try:
        tools = await mcp.list_tools()
        names = sorted(t.name for t in tools)
        errors: list[str] = []
    except Exception as e:
        names = []
        errors = [str(e)]
    return JSONResponse(
        {
            "tools": names,
            "system": {"platform": sys.platform, "python": sys.version.split()[0], "version": VERSION},
            "errors": errors,
        }
    )


class McpBarePathMiddleware:
    """Rewrite bare `/mcp` to `/mcp/` (Starlette Mount only matches `/mcp/*`)."""

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        if scope.get("type") == "http" and scope.get("path") == "/mcp":
            scope = dict(scope)
            scope["path"] = "/mcp/"
        await self.app(scope, receive, send)


@asynccontextmanager
async def app_lifespan(app: Starlette):  # type: ignore[no-untyped-def]
    """Parent lifespan composing the mounted MCP sub-app lifespan (BUG-038 fix)."""
    async with mcp_http.lifespan(app):
        yield


def create_app() -> Starlette:
    """Build the Starlette parent: REST routes + mounted MCP with lifespan + CORS."""
    global mcp_http
    mcp_http = mcp.http_app(path="/")
    app = Starlette(
        routes=[
            Route("/api/health", health, methods=["GET"]),
            Route("/api/status", status, methods=["GET"]),
            Route("/api/tools", tools_list, methods=["GET"]),
            Route("/api/skills", skills_list, methods=["GET"]),
            Route("/api/capabilities", capabilities, methods=["GET"]),
            Route("/api/llm/discover", llm_discover, methods=["GET"]),
            Route("/api/llm/providers", llm_providers, methods=["GET"]),
            Route("/api/llm/models", llm_models, methods=["GET"]),
            Route("/api/llm/onboarding", llm_onboarding, methods=["GET"]),
            Route("/api/chat", chat, methods=["POST"]),
            Route("/api/llm/chat", llm_chat, methods=["POST"]),
            Route("/api/shutdown", shutdown, methods=["POST"]),
            Route("/api/v1/diagnostics", diagnostics, methods=["GET"]),
            Route("/health", health, methods=["GET"]),
            Mount("/mcp", app=mcp_http),
        ],
        lifespan=app_lifespan,
    )
    app.add_middleware(McpBarePathMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:11187",
            "http://localhost:11187",
            "http://127.0.0.1:11188",
            "http://localhost:11188",
            "http://tauri.localhost",
            "https://tauri.localhost",
            "tauri://localhost",
        ],
        allow_origin_regex=FLEET_ORIGIN_REGEX,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    return app


mcp_http: Any = None


def run() -> None:
    """Entry point: stdio (Claude Desktop) by default for ``--stdio``/MCP_TRANSPORT=stdio,
    else HTTP via uvicorn (webapp + start.ps1).

    ## Return Format
    None (blocks serving).
    ## Examples
    python -m komga_mcp.server --port 11187
    python -m komga_mcp.server --stdio
    """
    parser = argparse.ArgumentParser(prog="komga-mcp")
    parser.add_argument("--port", type=int, default=BACKEND_DEFAULT_PORT)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--stdio", action="store_true", help="Serve MCP over stdio (Claude Desktop)")
    args, _unknown = parser.parse_known_args()
    stdio = args.stdio or os.getenv("MCP_TRANSPORT", "http").strip().lower() == "stdio"
    if stdio:
        logger.info("komga-mcp %s on stdio", VERSION)
        asyncio.run(mcp.run_stdio_async())
        return
    logger.info("komga-mcp %s on http://%s:%s", VERSION, args.host, args.port)
    import uvicorn

    uvicorn.run(create_app(), host=args.host, port=args.port)


if __name__ == "__main__":
    run()
