import pytest

from komga_mcp.tools.komga_tools import komga_system


@pytest.mark.asyncio
async def test_status():
    r = await komga_system("status")
    assert r["success"] is True
    assert "mock" in r or "MOCK" in r["message"]
