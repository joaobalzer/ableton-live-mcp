"""Automation tools — clip envelopes and parameter automation."""

from mcp.server.fastmcp import FastMCP

from ableton_live_mcp.connection import AbletonConnection


def register(mcp: FastMCP, conn: AbletonConnection):
    """Register all automation tools with the MCP server."""

    @mcp.tool()
    def get_clip_envelope(track_index: int, scene_index: int, param_index: int = 0) -> str:
        """Check if a clip has automation for a specific parameter.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
            param_index: Index of the parameter to check (0-based)
        """
        result = conn.send("get_clip_envelope", {
            "track_index": track_index,
            "scene_index": scene_index,
            "param_index": param_index,
        })
        if result["status"] == "success":
            has = result["result"]["has_envelope"]
            return f"Envelope {'exists' if has else 'does not exist'} for param {param_index}"
        return result["message"]

    @mcp.tool()
    def set_clip_envelope_point(
        track_index: int,
        scene_index: int,
        param_index: int,
        time: float,
        value: float,
    ) -> str:
        """Insert an automation point in a clip envelope.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
            param_index: Index of the parameter (0-based)
            time: Time position in beats
            value: Automation value at this point
        """
        result = conn.send("set_clip_envelope", {
            "track_index": track_index,
            "scene_index": scene_index,
            "param_index": param_index,
            "time": time,
            "value": value,
        })
        return "Envelope point added" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def clear_clip_envelope(track_index: int, scene_index: int, param_index: int) -> str:
        """Clear all automation for a parameter in a clip.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
            param_index: Index of the parameter (0-based)
        """
        result = conn.send("clear_clip_envelope", {
            "track_index": track_index,
            "scene_index": scene_index,
            "param_index": param_index,
        })
        return "Envelope cleared" if result["status"] == "success" else result["message"]
