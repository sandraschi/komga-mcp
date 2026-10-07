import logging
from typing import Annotated, Literal

from pydantic import Field

logger = logging.getLogger(__name__)

MOCK_LIBS = [
    {"id": "lib-mock-1", "name": "Mock Library - Joe Mocky", "type": "MANGA", "size": 42},
    {"id": "lib-mock-2", "name": "Sandra Mockinger Comics", "type": "COMIC", "size": 17},
]
MOCK_SERIES = [
    {"id": "ser-1", "name": "Mock One Piece - Joe Mocky", "libraryId": "lib-mock-1", "booksCount": 5},
    {"id": "ser-2", "name": "Sandra Mockinger Tales", "libraryId": "lib-mock-1", "booksCount": 3},
]
MOCK_BOOKS = [
    {"id": "book-1", "name": "Chapter 1", "seriesId": "ser-1", "readProgress": 0.5},
    {"id": "book-2", "name": "Chapter 2", "seriesId": "ser-1", "readProgress": 0},
]


def _error(msg, typ="general"):
    logger.exception("Tool error %s [%s]", msg, typ)
    return {
        "success": False,
        "message": msg,
        "error": msg,
        "error_type": typ,
        "suggestions": ["Check .env KOMGA_URL/KOMGA_USER", "MOCK_MODE=1 returns mock data"],
    }


async def komga_library(
    operation: Annotated[Literal["list", "get"], Field(description="Operation - list or get")],
    library_id: Annotated[str | None, Field(description="Library ID for get")] = None,
    limit: Annotated[int, Field(description="Pagination limit", ge=1, le=100)] = 50,
    offset: Annotated[int, Field(description="Offset")] = 0,
):
    """[RATIONALE] Industrial portmanteau consolidates Komga library ops to avoid tool explosion.
    ## Return Format
    {"success": bool, "message": str, "result": {"items": list, "has_more": bool, "total": int}}
    ## Examples
    komga_library(operation="list", limit=20)
    komga_library(operation="get", library_id="lib-mock-1")
    """
    try:
        if operation == "list":
            items = MOCK_LIBS[offset : offset + limit]
            return {
                "success": True,
                "message": f"Found {len(items)} libraries (MOCK)",
                "result": {"items": items, "has_more": len(MOCK_LIBS) > offset + limit, "total": len(MOCK_LIBS)},
                "mock": True,
            }
        if operation == "get":
            for x in MOCK_LIBS:
                if x["id"] == library_id:
                    return {"success": True, "message": f"Library {library_id}", "result": x, "mock": True}
            return _error(f"Library {library_id} not found", "not_found")
    except Exception as e:
        return _error(str(e))


async def komga_series(
    operation: Annotated[Literal["list", "search", "get"], Field(description="Op")] = "list",
    series_id: str | None = None,
    query: str | None = None,
    library_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
):
    """[RATIONALE] Portmanteau for series browsing/search.
    ## Return Format
    {"success": bool, "message": str, "result": {"items": list, "has_more": bool}}
    ## Examples
    komga_series(operation="list", limit=20)
    komga_series(operation="search", query="Mock")
    """
    try:
        if operation == "list":
            items = MOCK_SERIES[offset : offset + limit]
            return {
                "success": True,
                "message": f"{len(items)} series (MOCK)",
                "result": {"items": items, "has_more": False, "total": len(items)},
                "mock": True,
            }
        if operation == "search":
            items = [s for s in MOCK_SERIES if query and query.lower() in s["name"].lower()]
            return {
                "success": True,
                "message": f"Found {len(items)} for {query}",
                "result": {"items": items, "has_more": False},
                "mock": True,
            }
        if operation == "get":
            for s in MOCK_SERIES:
                if s["id"] == series_id:
                    return {"success": True, "message": f"Series {series_id}", "result": s, "mock": True}
            return _error("not found", "not_found")
    except Exception as e:
        return _error(str(e))


async def komga_books(
    operation: Annotated[Literal["list", "get", "mark_progress"], Field(description="Op")] = "list",
    book_id: str | None = None,
    series_id: str | None = None,
    progress: float | None = None,
    limit: int = 50,
    offset: int = 0,
):
    """[RATIONALE] Books and read progress.
    ## Return Format
    {"success": bool, "message": str, "result": dict}
    ## Examples
    komga_books(operation="list", series_id="ser-1")
    komga_books(operation="mark_progress", book_id="book-1", progress=0.5)
    """
    try:
        if operation == "list":
            items = MOCK_BOOKS[offset : offset + limit]
            return {
                "success": True,
                "message": f"{len(items)} books (MOCK)",
                "result": {"items": items, "has_more": False, "total": len(items)},
                "mock": True,
            }
        if operation == "get":
            for b in MOCK_BOOKS:
                if b["id"] == book_id:
                    return {"success": True, "message": b["name"], "result": b, "mock": True}
            return _error("book not found", "not_found")
        if operation == "mark_progress":
            return {
                "success": True,
                "message": f"Progress {progress} set for {book_id} (MOCK)",
                "result": {"book_id": book_id, "progress": progress},
                "mock": True,
            }
    except Exception as e:
        return _error(str(e))


async def komga_users(
    operation: Annotated[Literal["list", "get"], Field(description="Op")] = "list", user_id: str | None = None
):
    """[RATIONALE] Portmanteau for user lookup.
    ## Return Format
    {"success": bool, "message": str, "result": {"items": list}}
    ## Examples
    komga_users(operation="list")
    """
    try:
        mock = [{"id": "u1", "email": "joe.mocky@example.com"}, {"id": "u2", "email": "sandra.mockinger@example.com"}]
        if operation == "list":
            return {"success": True, "message": "2 users (MOCK)", "result": {"items": mock}, "mock": True}
        for u in mock:
            if u["id"] == user_id:
                return {"success": True, "message": u["email"], "result": u, "mock": True}
        return _error("user not found", "not_found")
    except Exception as e:
        return _error(str(e))


async def komga_system(operation: Annotated[Literal["status"], Field(description="Op")] = "status"):
    """[RATIONALE] Health/status singleton.
    ## Return Format
    {"success": bool, "message": str, "result": {"status": str, "version": str}}
    ## Examples
    komga_system(operation="status")
    """
    try:
        return {
            "success": True,
            "message": "Komga MOCK status - configure KOMGA_URL for live",
            "result": {"status": "mock", "version": "MOCK 1.26.3", "uptime": "N/A", "mock": True},
            "mock": True,
        }
    except Exception as e:
        return _error(str(e))
