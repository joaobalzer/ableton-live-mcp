"""Clip management tools — create, edit, fire, and configure clips."""

import json

from mcp.server.fastmcp import FastMCP

from ableton_live_mcp.connection import AbletonConnection


def register(mcp: FastMCP, conn: AbletonConnection):
    """Register all clip tools with the MCP server."""

    @mcp.tool()
    def get_clips(track_index: int) -> str:
        """Get all clips in a track.

        Args:
            track_index: Index of the track (0-based)
        """
        result = conn.send("get_clips", {"track_index": track_index})
        if result["status"] == "success":
            clips = result["result"]["clips"]
            if not clips:
                return f"No clips in track {track_index}"
            lines = []
            for c in clips:
                clip_type = "MIDI" if c["is_midi_clip"] else "Audio"
                state = "playing" if c["is_playing"] else "stopped"
                lines.append(
                    f"  [scene {c['scene_index']}] {c['name']} ({clip_type}) "
                    f"| {state} | length: {c['length']:.1f}"
                )
            return f"Clips in track {track_index}:\n" + "\n".join(lines)
        return result["message"]

    @mcp.tool()
    def get_clip_info(track_index: int, scene_index: int) -> str:
        """Get detailed info about a specific clip.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
        """
        result = conn.send("get_clip_info", {
            "track_index": track_index, "scene_index": scene_index,
        })
        if result["status"] == "success":
            return json.dumps(result["result"], indent=2)
        return result["message"]

    @mcp.tool()
    def create_clip(track_index: int, scene_index: int, length: float = 4.0, name: str | None = None) -> str:
        """Create a new empty MIDI clip in a slot.

        Args:
            track_index: Index of the MIDI track (0-based)
            scene_index: Index of the scene/slot (0-based)
            length: Clip length in beats (default: 4.0 = 1 bar in 4/4)
            name: Optional name for the clip
        """
        params = {"track_index": track_index, "scene_index": scene_index, "length": length}
        if name:
            params["name"] = name
        result = conn.send("create_clip", params)
        if result["status"] == "success":
            r = result["result"]
            return f"Created clip '{r['name']}' ({r['length']:.1f} beats) at track {track_index}, scene {scene_index}"
        return result["message"]

    @mcp.tool()
    def delete_clip(track_index: int, scene_index: int) -> str:
        """Delete a clip from a slot.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
        """
        result = conn.send("delete_clip", {
            "track_index": track_index, "scene_index": scene_index,
        })
        return "Clip deleted" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def duplicate_clip(track_index: int, scene_index: int, target_scene: int | None = None) -> str:
        """Duplicate a clip to another scene slot.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the source scene (0-based)
            target_scene: Target scene index (default: next scene)
        """
        params = {"track_index": track_index, "scene_index": scene_index}
        if target_scene is not None:
            params["target_scene"] = target_scene
        result = conn.send("duplicate_clip", params)
        return "Clip duplicated" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def fire_clip(track_index: int, scene_index: int) -> str:
        """Launch/fire a clip to start playing it.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
        """
        result = conn.send("fire_clip", {
            "track_index": track_index, "scene_index": scene_index,
        })
        return "Clip fired" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def stop_clip(track_index: int, scene_index: int) -> str:
        """Stop a playing clip.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
        """
        result = conn.send("stop_clip", {
            "track_index": track_index, "scene_index": scene_index,
        })
        return "Clip stopped" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def set_clip_name(track_index: int, scene_index: int, name: str) -> str:
        """Rename a clip.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
            name: New name for the clip
        """
        result = conn.send("set_clip_name", {
            "track_index": track_index, "scene_index": scene_index, "name": name,
        })
        return f"Clip renamed to '{name}'" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def set_clip_loop(
        track_index: int,
        scene_index: int,
        looping: bool | None = None,
        loop_start: float | None = None,
        loop_end: float | None = None,
    ) -> str:
        """Configure clip loop settings.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
            looping: Enable or disable looping
            loop_start: Loop start position in beats
            loop_end: Loop end position in beats
        """
        params = {"track_index": track_index, "scene_index": scene_index}
        if looping is not None:
            params["looping"] = looping
        if loop_start is not None:
            params["loop_start"] = loop_start
        if loop_end is not None:
            params["loop_end"] = loop_end
        result = conn.send("set_clip_loop", params)
        return "Clip loop settings updated" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def set_clip_gain(track_index: int, scene_index: int, gain: float) -> str:
        """Set the gain of an audio clip.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
            gain: Gain level from 0.0 to 1.0
        """
        result = conn.send("set_clip_gain", {
            "track_index": track_index, "scene_index": scene_index, "gain": gain,
        })
        if result["status"] == "success":
            return f"Clip gain set to {result['result']['gain']:.2f}"
        return result["message"]

    @mcp.tool()
    def set_clip_pitch(track_index: int, scene_index: int, coarse: int | None = None, fine: float | None = None) -> str:
        """Set the pitch of an audio clip.

        Args:
            track_index: Index of the track (0-based)
            scene_index: Index of the scene/slot (0-based)
            coarse: Coarse pitch in semitones (-48 to +48)
            fine: Fine pitch in cents (-50 to +50)
        """
        params = {"track_index": track_index, "scene_index": scene_index}
        if coarse is not None:
            params["coarse"] = coarse
        if fine is not None:
            params["fine"] = fine
        result = conn.send("set_clip_pitch", params)
        return "Clip pitch updated" if result["status"] == "success" else result["message"]
