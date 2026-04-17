"""Browser tools — navigate and load instruments, effects, and samples."""

import json

from mcp.server.fastmcp import FastMCP

from ableton_live_mcp.connection import AbletonConnection


def register(mcp: FastMCP, conn: AbletonConnection):
    """Register all browser tools with the MCP server."""

    @mcp.tool()
    def browse_items(path: str = "") -> str:
        """Browse items in Ableton's browser.

        Args:
            path: Path to browse (empty for top-level categories)
        """
        result = conn.send("browse_items", {"path": path})
        if result["status"] == "success":
            items = result["result"]["items"]
            if not items:
                return "No items found"
            lines = []
            for item in items:
                icon = "folder" if item.get("is_folder") else "file"
                lines.append(f"  [{icon}] {item['name']}")
            return "Browser items:\n" + "\n".join(lines)
        return result["message"]

    @mcp.tool()
    def search_browser(query: str) -> str:
        """Search for items in Ableton's browser (instruments, effects, samples).

        Args:
            query: Search query string
        """
        result = conn.send("search_browser", {"query": query})
        if result["status"] == "success":
            items = result["result"]["results"]
            if not items:
                return f"No results for '{query}'"
            lines = []
            for item in items:
                uri_str = f" | uri: {item['uri']}" if item.get("uri") else ""
                lines.append(f"  {item['name']}{uri_str}")
            return f"Search results for '{query}':\n" + "\n".join(lines)
        return result["message"]
