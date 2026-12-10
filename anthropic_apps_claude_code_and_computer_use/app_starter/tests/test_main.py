import asyncio

from main import mcp


def test_document_path_tool_is_registered():
    """The document path tool is exposed by the MCP server."""
    tools = asyncio.run(mcp.list_tools())

    assert "document_path_to_markdown" in {tool.name for tool in tools}
