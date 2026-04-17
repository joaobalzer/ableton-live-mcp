"""Mixing and metering tools — levels, sends, and monitoring."""

from mcp.server.fastmcp import FastMCP

from ableton_live_mcp.connection import AbletonConnection


def register(mcp: FastMCP, conn: AbletonConnection):
    """Register all mixing tools with the MCP server."""

    @mcp.tool()
    def get_track_meter(track_index: int) -> str:
        """Get the current output level (peak meter) of a track.

        Args:
            track_index: Index of the track (0-based)
        """
        result = conn.send("get_track_meter", {"track_index": track_index})
        if result["status"] == "success":
            r = result["result"]
            return f"Track {track_index} meter — L: {r['peak_left']:.4f} | R: {r['peak_right']:.4f}"
        return result["message"]

    @mcp.tool()
    def get_session_overview() -> str:
        """Get a full overview of the session — tracks, scenes, tempo, and state."""
        info_result = conn.send("get_session_info")
        if info_result["status"] != "success":
            return info_result["message"]

        info = info_result["result"]
        lines = [
            "Session Overview:",
            f"  Tempo: {info['tempo']} BPM",
            f"  Time Signature: {info['signature_numerator']}/{info['signature_denominator']}",
            f"  Playing: {'Yes' if info['is_playing'] else 'No'}",
            f"  Metronome: {'On' if info['metronome'] else 'Off'}",
            f"  Position: {info['current_song_time']:.2f} beats",
            f"  Tracks: {info['track_count']}",
            f"  Return Tracks: {info['return_track_count']}",
            f"  Scenes: {info['scene_count']}",
        ]

        tracks_result = conn.send("get_tracks")
        if tracks_result["status"] == "success":
            lines.append("\nTracks:")
            for t in tracks_result["result"]["tracks"]:
                flags = []
                if t.get("mute"):
                    flags.append("M")
                if t.get("solo"):
                    flags.append("S")
                if t.get("arm"):
                    flags.append("R")
                flag_str = f" [{'/'.join(flags)}]" if flags else ""
                lines.append(f"  [{t['index']}] {t['name']}{flag_str}")

        return "\n".join(lines)

    @mcp.tool()
    def select_track(track_index: int) -> str:
        """Select a track in the Ableton UI (focuses it in the detail view).

        Args:
            track_index: Index of the track (0-based)
        """
        result = conn.send("select_track", {"track_index": track_index})
        return "Track selected" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def select_scene(scene_index: int) -> str:
        """Select a scene in the Ableton UI.

        Args:
            scene_index: Index of the scene (0-based)
        """
        result = conn.send("select_scene", {"scene_index": scene_index})
        return "Scene selected" if result["status"] == "success" else result["message"]
