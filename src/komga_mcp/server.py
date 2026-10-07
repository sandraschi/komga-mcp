import logging
import os

from fastmcp import FastMCP
from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse
from starlette.routing import Route

from .tools.komga_tools import komga_books, komga_library, komga_series, komga_system, komga_users

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
mcp = FastMCP("komga-mcp")


@mcp.tool(annotations={"readOnlyHint": True})
async def komga_library_tool(operation: str, library_id: str | None = None, limit: int = 50, offset: int = 0):
    return await komga_library(operation, library_id, limit, offset)


@mcp.tool(annotations={"readOnlyHint": True})
async def komga_series_tool(
    operation: str = "list",
    series_id: str | None = None,
    query: str | None = None,
    library_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
):
    return await komga_series(operation, series_id, query, library_id, limit, offset)


@mcp.tool(annotations={})
async def komga_books_tool(
    operation: str = "list",
    book_id: str | None = None,
    series_id: str | None = None,
    progress: float | None = None,
    limit: int = 50,
    offset: int = 0,
):
    return await komga_books(operation, book_id, series_id, progress, limit, offset)


@mcp.tool(annotations={"readOnlyHint": True})
async def komga_users_tool(operation: str = "list", user_id: str | None = None):
    return await komga_users(operation, user_id)


@mcp.tool(annotations={"readOnlyHint": True})
async def komga_system_tool(operation: str = "status"):
    return await komga_system(operation)


@mcp.tool(app=True)
async def show_komga_status_prefab():
    from fastmcp.tools import ToolResult
    from prefab_ui import Badge, Card, CardContent, CardHeader, CardTitle, PrefabApp, Text

    data = await komga_system("status")
    app = PrefabApp(
        title="Komga Status",
        cards=[
            Card(
                children=[
                    CardHeader(children=[CardTitle(text="Komga MOCK")]),
                    CardContent(children=[Text(text=data["message"]), Badge(text="MOCK", variant="secondary")]),
                ]
            )
        ],
    )
    return ToolResult(content=str(data), structured_content=app)


async def health(request):
    return JSONResponse(
        {"status": "ok", "service": "komga-mcp", "version": "0.1.0", "mock": os.getenv("MOCK_MODE", "1") == "1"}
    )


async def tools_list(request):
    try:
        tools = await mcp.list_tools()
        return JSONResponse({"tools": sorted(t.name for t in tools)})
    except Exception:
        return JSONResponse({"tools": []})


def create_app():
    from starlette.routing import Mount

    mcp_http = mcp.http_app(path="/")
    app = Starlette(
        routes=[
            Route("/api/health", health),
            Route("/api/tools", tools_list),
            Route("/health", health),
            Mount("/mcp", app=mcp_http),
        ]
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:11188",
            "http://localhost:11188",
            "http://127.0.0.1:11187",
            "http://localhost:11187",
        ],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    return app


def run():
    import sys

    port = 11187
    if "--port" in sys.argv:
        port = int(sys.argv[sys.argv.index("--port") + 1])
    logger.info(f"Starting komga-mcp on {port}")
    import uvicorn

    uvicorn.run(create_app(), host="127.0.0.1", port=port)


if __name__ == "__main__":
    run()
