"""Transport control tools — play, stop, record, tempo, metronome, loop, etc."""

from mcp.server.fastmcp import FastMCP

from ableton_live_mcp.connection import AbletonConnection


def register(mcp: FastMCP, conn: AbletonConnection):
    """Register all transport tools with the MCP server."""

    @mcp.tool()
    def play() -> str:
        """Start playback in Ableton Live."""
        result = conn.send("play")
        return "Playback started" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def stop() -> str:
        """Stop playback in Ableton Live."""
        result = conn.send("stop")
        return "Playback stopped" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def stop_all_clips() -> str:
        """Stop all playing clips in the session."""
        result = conn.send("stop_all_clips")
        return "All clips stopped" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def continue_playing() -> str:
        """Continue playback from current position."""
        result = conn.send("continue_playing")
        return "Continuing playback" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def toggle_record() -> str:
        """Toggle recording mode on/off."""
        result = conn.send("record")
        if result["status"] == "success":
            state = "ON" if result["result"]["record_mode"] else "OFF"
            return f"Recording mode: {state}"
        return result["message"]

    @mcp.tool()
    def toggle_overdub() -> str:
        """Toggle MIDI overdub mode on/off."""
        result = conn.send("overdub")
        if result["status"] == "success":
            state = "ON" if result["result"]["overdub"] else "OFF"
            return f"Overdub mode: {state}"
        return result["message"]

    @mcp.tool()
    def capture_midi() -> str:
        """Capture recently played MIDI notes into a new clip (Ableton 10+)."""
        result = conn.send("capture_midi")
        return "MIDI captured" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def get_tempo() -> str:
        """Get the current session tempo in BPM."""
        result = conn.send("get_tempo")
        if result["status"] == "success":
            return f"Current tempo: {result['result']['tempo']} BPM"
        return result["message"]

    @mcp.tool()
    def set_tempo(bpm: float) -> str:
        """Set the session tempo. Range: 20-999 BPM.

        Args:
            bpm: Tempo in beats per minute (20.0 to 999.0)
        """
        result = conn.send("set_tempo", {"tempo": bpm})
        if result["status"] == "success":
            return f"Tempo set to {result['result']['tempo']} BPM"
        return result["message"]

    @mcp.tool()
    def get_time_signature() -> str:
        """Get the current time signature (e.g. 4/4, 3/4, 6/8)."""
        result = conn.send("get_time_signature")
        if result["status"] == "success":
            r = result["result"]
            return f"Time signature: {r['numerator']}/{r['denominator']}"
        return result["message"]

    @mcp.tool()
    def set_time_signature(numerator: int, denominator: int) -> str:
        """Set the time signature.

        Args:
            numerator: Beats per bar (e.g. 4 for 4/4 time)
            denominator: Note value per beat (e.g. 4 for quarter note)
        """
        result = conn.send("set_time_signature", {
            "numerator": numerator, "denominator": denominator,
        })
        if result["status"] == "success":
            r = result["result"]
            return f"Time signature set to {r['numerator']}/{r['denominator']}"
        return result["message"]

    @mcp.tool()
    def toggle_metronome(enabled: bool | None = None) -> str:
        """Toggle the metronome on or off.

        Args:
            enabled: True to enable, False to disable. Omit to toggle.
        """
        if enabled is None:
            current = conn.send("get_metronome")
            if current["status"] == "success":
                enabled = not current["result"]["metronome"]
            else:
                enabled = True
        result = conn.send("set_metronome", {"enabled": enabled})
        if result["status"] == "success":
            state = "ON" if result["result"]["metronome"] else "OFF"
            return f"Metronome: {state}"
        return result["message"]

    @mcp.tool()
    def get_loop() -> str:
        """Get arrangement loop settings."""
        result = conn.send("get_loop")
        if result["status"] == "success":
            r = result["result"]
            state = "enabled" if r["loop"] else "disabled"
            return f"Loop: {state} | Start: {r['loop_start']} | Length: {r['loop_length']}"
        return result["message"]

    @mcp.tool()
    def set_loop(enabled: bool | None = None, start: float | None = None, length: float | None = None) -> str:
        """Configure the arrangement loop.

        Args:
            enabled: Enable or disable the loop
            start: Loop start position in beats
            length: Loop length in beats
        """
        params = {}
        if enabled is not None:
            params["enabled"] = enabled
        if start is not None:
            params["start"] = start
        if length is not None:
            params["length"] = length
        result = conn.send("set_loop", params)
        if result["status"] == "success":
            r = result["result"]
            state = "enabled" if r["loop"] else "disabled"
            return f"Loop: {state} | Start: {r['loop_start']} | Length: {r['loop_length']}"
        return result["message"]

    @mcp.tool()
    def get_song_time() -> str:
        """Get the current playback position in beats."""
        result = conn.send("get_song_time")
        if result["status"] == "success":
            return f"Current position: {result['result']['current_song_time']:.2f} beats"
        return result["message"]

    @mcp.tool()
    def jump_to_time(time: float) -> str:
        """Jump to a specific position in the arrangement.

        Args:
            time: Position in beats to jump to
        """
        result = conn.send("set_song_time", {"time": time})
        if result["status"] == "success":
            return f"Jumped to {result['result']['current_song_time']:.2f} beats"
        return result["message"]

    @mcp.tool()
    def set_swing(amount: float) -> str:
        """Set the global swing amount.

        Args:
            amount: Swing amount from 0.0 (no swing) to 1.0 (max swing)
        """
        result = conn.send("set_swing", {"amount": amount})
        if result["status"] == "success":
            return f"Swing set to {result['result']['swing_amount']:.1%}"
        return result["message"]

    @mcp.tool()
    def undo() -> str:
        """Undo the last action in Ableton Live."""
        result = conn.send("undo")
        return "Undo performed" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def redo() -> str:
        """Redo the last undone action in Ableton Live."""
        result = conn.send("redo")
        return "Redo performed" if result["status"] == "success" else result["message"]
