"""Track management tools — create, edit, delete, and control tracks."""

import json

from mcp.server.fastmcp import FastMCP

from ableton_live_mcp.connection import AbletonConnection


def register(mcp: FastMCP, conn: AbletonConnection):
    """Register all track tools with the MCP server."""

    @mcp.tool()
    def get_tracks() -> str:
        """Get a list of all tracks in the session with their properties."""
        result = conn.send("get_tracks")
        if result["status"] == "success":
            tracks = result["result"]["tracks"]
            if not tracks:
                return "No tracks in session"
            lines = []
            for t in tracks:
                flags = []
                if t.get("mute"):
                    flags.append("MUTED")
                if t.get("solo"):
                    flags.append("SOLO")
                if t.get("arm"):
                    flags.append("ARMED")
                flag_str = f" [{', '.join(flags)}]" if flags else ""
                lines.append(
                    f"  [{t['index']}] {t['name']}{flag_str} "
                    f"| vol: {t['volume']:.2f} | pan: {t['pan']:.2f}"
                )
            return "Tracks:\n" + "\n".join(lines)
        return result["message"]

    @mcp.tool()
    def get_track_info(track_index: int) -> str:
        """Get detailed info about a specific track including sends and devices.

        Args:
            track_index: Index of the track (0-based)
        """
        result = conn.send("get_track_info", {"track_index": track_index})
        if result["status"] == "success":
            return json.dumps(result["result"], indent=2)
        return result["message"]

    @mcp.tool()
    def create_midi_track(name: str | None = None, index: int = -1) -> str:
        """Create a new MIDI track.

        Args:
            name: Name for the new track
            index: Position to insert (-1 = end)
        """
        params = {"index": index}
        if name:
            params["name"] = name
        result = conn.send("create_midi_track", params)
        if result["status"] == "success":
            r = result["result"]
            return f"Created MIDI track '{r['name']}' at index {r['index']}"
        return result["message"]

    @mcp.tool()
    def create_audio_track(name: str | None = None, index: int = -1) -> str:
        """Create a new audio track.

        Args:
            name: Name for the new track
            index: Position to insert (-1 = end)
        """
        params = {"index": index}
        if name:
            params["name"] = name
        result = conn.send("create_audio_track", params)
        if result["status"] == "success":
            r = result["result"]
            return f"Created audio track '{r['name']}' at index {r['index']}"
        return result["message"]

    @mcp.tool()
    def create_return_track(name: str | None = None) -> str:
        """Create a new return track (for send effects like reverb, delay).

        Args:
            name: Name for the return track
        """
        params = {}
        if name:
            params["name"] = name
        result = conn.send("create_return_track", params)
        if result["status"] == "success":
            r = result["result"]
            return f"Created return track '{r['name']}'"
        return result["message"]

    @mcp.tool()
    def delete_track(track_index: int) -> str:
        """Delete a track from the session.

        Args:
            track_index: Index of the track to delete (0-based)
        """
        result = conn.send("delete_track", {"track_index": track_index})
        return "Track deleted" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def duplicate_track(track_index: int) -> str:
        """Duplicate a track with all its clips and devices.

        Args:
            track_index: Index of the track to duplicate (0-based)
        """
        result = conn.send("duplicate_track", {"track_index": track_index})
        return "Track duplicated" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def set_track_name(track_index: int, name: str) -> str:
        """Rename a track.

        Args:
            track_index: Index of the track (0-based)
            name: New name for the track
        """
        result = conn.send("set_track_name", {"track_index": track_index, "name": name})
        return f"Track renamed to '{name}'" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def set_track_volume(track_index: int, volume: float) -> str:
        """Set track volume.

        Args:
            track_index: Index of the track (0-based)
            volume: Volume level from 0.0 (silent) to 1.0 (max). 0.85 = 0dB
        """
        result = conn.send("set_track_volume", {"track_index": track_index, "volume": volume})
        if result["status"] == "success":
            return f"Track volume set to {result['result']['volume']:.2f}"
        return result["message"]

    @mcp.tool()
    def set_track_pan(track_index: int, pan: float) -> str:
        """Set track panning.

        Args:
            track_index: Index of the track (0-based)
            pan: Pan position from -1.0 (full left) to 1.0 (full right). 0.0 = center
        """
        result = conn.send("set_track_pan", {"track_index": track_index, "pan": pan})
        if result["status"] == "success":
            return f"Track pan set to {result['result']['pan']:.2f}"
        return result["message"]

    @mcp.tool()
    def set_track_mute(track_index: int, mute: bool | None = None) -> str:
        """Mute or unmute a track.

        Args:
            track_index: Index of the track (0-based)
            mute: True to mute, False to unmute. Omit to toggle.
        """
        params = {"track_index": track_index}
        if mute is not None:
            params["mute"] = mute
        result = conn.send("set_track_mute", params)
        if result["status"] == "success":
            state = "muted" if result["result"]["mute"] else "unmuted"
            return f"Track {state}"
        return result["message"]

    @mcp.tool()
    def set_track_solo(track_index: int, solo: bool | None = None) -> str:
        """Solo or unsolo a track.

        Args:
            track_index: Index of the track (0-based)
            solo: True to solo, False to unsolo. Omit to toggle.
        """
        params = {"track_index": track_index}
        if solo is not None:
            params["solo"] = solo
        result = conn.send("set_track_solo", params)
        if result["status"] == "success":
            state = "soloed" if result["result"]["solo"] else "unsoloed"
            return f"Track {state}"
        return result["message"]

    @mcp.tool()
    def set_track_arm(track_index: int, arm: bool | None = None) -> str:
        """Arm or disarm a track for recording.

        Args:
            track_index: Index of the track (0-based)
            arm: True to arm, False to disarm. Omit to toggle.
        """
        params = {"track_index": track_index}
        if arm is not None:
            params["arm"] = arm
        result = conn.send("set_track_arm", params)
        if result["status"] == "success":
            state = "armed" if result["result"]["arm"] else "disarmed"
            return f"Track {state}"
        return result["message"]

    @mcp.tool()
    def set_track_send(track_index: int, send_index: int, value: float) -> str:
        """Set the send level for a track.

        Args:
            track_index: Index of the track (0-based)
            send_index: Index of the send (0=A, 1=B, etc.)
            value: Send level from 0.0 to 1.0
        """
        result = conn.send("set_track_send", {
            "track_index": track_index,
            "send_index": send_index,
            "value": value,
        })
        if result["status"] == "success":
            return f"Send {chr(65 + send_index)} set to {result['result']['value']:.2f}"
        return result["message"]

    @mcp.tool()
    def set_track_color(track_index: int, color: int) -> str:
        """Set the color of a track.

        Args:
            track_index: Index of the track (0-based)
            color: Color index (Ableton color palette integer)
        """
        result = conn.send("set_track_color", {"track_index": track_index, "color": color})
        return "Track color updated" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def get_return_tracks() -> str:
        """Get a list of all return tracks (A, B, C, etc.)."""
        result = conn.send("get_return_tracks")
        if result["status"] == "success":
            returns = result["result"]["return_tracks"]
            if not returns:
                return "No return tracks"
            lines = []
            for t in returns:
                letter = chr(65 + t["index"])
                lines.append(f"  [{letter}] {t['name']} | vol: {t['volume']:.2f}")
            return "Return tracks:\n" + "\n".join(lines)
        return result["message"]

    @mcp.tool()
    def get_master_track() -> str:
        """Get master track volume and pan."""
        result = conn.send("get_master_track")
        if result["status"] == "success":
            r = result["result"]
            return f"Master track | vol: {r['volume']:.2f} | pan: {r['pan']:.2f}"
        return result["message"]

    @mcp.tool()
    def set_master_volume(volume: float) -> str:
        """Set the master track volume.

        Args:
            volume: Volume from 0.0 (silent) to 1.0 (max). 0.85 = 0dB
        """
        result = conn.send("set_master_volume", {"volume": volume})
        return "Master volume updated" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def unsolo_all() -> str:
        """Unsolo all tracks."""
        result = conn.send("unsolo_all")
        return "All tracks unsoloed" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def unmute_all() -> str:
        """Unmute all tracks."""
        result = conn.send("unmute_all")
        return "All tracks unmuted" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def fold_track(track_index: int, fold: bool | None = None) -> str:
        """Fold or unfold a group track.

        Args:
            track_index: Index of the group track (0-based)
            fold: True to fold, False to unfold. Omit to toggle.
        """
        params = {"track_index": track_index}
        if fold is not None:
            params["fold"] = fold
        result = conn.send("fold_track", params)
        if result["status"] == "success":
            return "Track fold state updated"
        return result["message"]
