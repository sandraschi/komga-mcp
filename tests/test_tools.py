import pytest

from komga_mcp.tools.komga_tools import komga_library


@pytest.mark.asyncio
async def test_list():
    r = await komga_library("list")
    assert r["success"] is True
    assert "items" in r["result"]
