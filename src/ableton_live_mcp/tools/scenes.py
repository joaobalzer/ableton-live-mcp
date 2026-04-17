"""Scene management tools — create, fire, delete, and configure scenes."""

from mcp.server.fastmcp import FastMCP

from ableton_live_mcp.connection import AbletonConnection


def register(mcp: FastMCP, conn: AbletonConnection):
    """Register all scene tools with the MCP server."""

    @mcp.tool()
    def get_scenes() -> str:
        """Get a list of all scenes in the session."""
        result = conn.send("get_scenes")
        if result["status"] == "success":
            scenes = result["result"]["scenes"]
            if not scenes:
                return "No scenes in session"
            lines = []
            for s in scenes:
                tempo_str = f" | tempo: {s['tempo']} BPM" if s.get("tempo") else ""
                state = " [TRIGGERED]" if s.get("is_triggered") else ""
                lines.append(f"  [{s['index']}] {s['name']}{state}{tempo_str}")
            return "Scenes:\n" + "\n".join(lines)
        return result["message"]

    @mcp.tool()
    def create_scene(index: int | None = None, name: str | None = None) -> str:
        """Create a new scene.

        Args:
            index: Position to insert (default: end of list)
            name: Optional name for the scene
        """
        params = {}
        if index is not None:
            params["index"] = index
        if name:
            params["name"] = name
        result = conn.send("create_scene", params)
        if result["status"] == "success":
            r = result["result"]
            return f"Created scene '{r['name']}' at index {r['index']}"
        return result["message"]

    @mcp.tool()
    def delete_scene(scene_index: int) -> str:
        """Delete a scene from the session.

        Args:
            scene_index: Index of the scene to delete (0-based)
        """
        result = conn.send("delete_scene", {"scene_index": scene_index})
        return "Scene deleted" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def duplicate_scene(scene_index: int) -> str:
        """Duplicate a scene with all its clips.

        Args:
            scene_index: Index of the scene to duplicate (0-based)
        """
        result = conn.send("duplicate_scene", {"scene_index": scene_index})
        return "Scene duplicated" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def fire_scene(scene_index: int) -> str:
        """Launch/fire a scene (triggers all clips in the scene row).

        Args:
            scene_index: Index of the scene to fire (0-based)
        """
        result = conn.send("fire_scene", {"scene_index": scene_index})
        return "Scene fired" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def set_scene_name(scene_index: int, name: str) -> str:
        """Rename a scene.

        Args:
            scene_index: Index of the scene (0-based)
            name: New name for the scene
        """
        result = conn.send("set_scene_name", {"scene_index": scene_index, "name": name})
        return f"Scene renamed to '{name}'" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def set_scene_color(scene_index: int, color: int) -> str:
        """Set the color of a scene.

        Args:
            scene_index: Index of the scene (0-based)
            color: Color index (Ableton color palette integer)
        """
        result = conn.send("set_scene_color", {"scene_index": scene_index, "color": color})
        return "Scene color updated" if result["status"] == "success" else result["message"]
