"""MIDI editing tools — add, remove, transpose, and manipulate MIDI notes."""

import json

from mcp.server.fastmcp import FastMCP

from ableton_live_mcp.connection import AbletonConnection


def register(mcp: FastMCP, conn: AbletonConnection):
    """Register all MIDI tools with the MCP server."""

    @mcp.tool()
    def get_notes(
        track_index: int,
        scene_index: int,
        start: float = 0.0,
        length: float | None = None,
    ) -> str:
        """Get all MIDI notes in a clip.

        Args:
            track_index: Index of the MIDI track (0-based)
            scene_index: Index of the scene/slot (0-based)
            start: Start position in beats (default: 0.0)
            length: Length to scan in beats (default: entire clip)
        """
        params = {"track_index": track_index, "scene_index": scene_index, "start": start}
        if length is not None:
            params["length"] = length
        result = conn.send("get_notes", params)
        if result["status"] == "success":
            notes = result["result"]["notes"]
            if not notes:
                return "No notes in clip"
            lines = []
            for n in notes:
                note_name = _midi_to_name(n["pitch"])
                lines.append(
                    f"  {note_name} (MIDI {n['pitch']}) "
                    f"| start: {n['start']:.3f} | dur: {n['duration']:.3f} "
                    f"| vel: {n['velocity']}"
                )
            return f"Notes ({len(notes)}):\n" + "\n".join(lines)
        return result["message"]

    @mcp.tool()
    def add_notes(track_index: int, scene_index: int, notes: list[dict]) -> str:
        """Add MIDI notes to a clip. Does NOT remove existing notes.

        Each note dict: {"pitch": 60, "start": 0.0, "duration": 1.0, "velocity": 100}

        Args:
            track_index: Index of the MIDI track (0-based)
            scene_index: Index of the scene/slot (0-based)
            notes: List of note dicts with pitch (0-127), start (beats), duration (beats), velocity (1-127)
        """
        result = conn.send("add_notes", {
            "track_index": track_index, "scene_index": scene_index, "notes": notes,
        })
        if result["status"] == "success":
            return f"Added {result['result']['added']} notes"
        return result["message"]

    @mcp.tool()
    def set_notes(track_index: int, scene_index: int, notes: list[dict]) -> str:
        """Replace ALL notes in a clip with new ones. Clears existing notes first.

        Each note dict: {"pitch": 60, "start": 0.0, "duration": 1.0, "velocity": 100}

        Args:
            track_index: Index of the MIDI track (0-based)
            scene_index: Index of the scene/slot (0-based)
            notes: List of note dicts with pitch (0-127), start (beats), duration (beats), velocity (1-127)
        """
        result = conn.send("set_notes", {
            "track_index": track_index, "scene_index": scene_index, "notes": notes,
        })
        if result["status"] == "success":
            return f"Set {result['result']['set']} notes (replaced all previous)"
        return result["message"]

    @mcp.tool()
    def remove_notes(
        track_index: int,
        scene_index: int,
        start: float = 0.0,
        length: float | None = None,
        pitch_min: int = 0,
        pitch_max: int = 127,
    ) -> str:
        """Remove MIDI notes from a region of a clip.

        Args:
            track_index: Index of the MIDI track (0-based)
            scene_index: Index of the scene/slot (0-based)
            start: Start of region in beats
            length: Length of region in beats (default: entire clip)
            pitch_min: Minimum pitch to remove (0-127)
            pitch_max: Maximum pitch to remove (0-127)
        """
        params = {
            "track_index": track_index,
            "scene_index": scene_index,
            "start": start,
            "pitch_min": pitch_min,
            "pitch_max": pitch_max,
        }
        if length is not None:
            params["length"] = length
        result = conn.send("remove_notes", params)
        return "Notes removed" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def add_chord(
        track_index: int,
        scene_index: int,
        root: int,
        chord_type: str = "major",
        start: float = 0.0,
        duration: float = 1.0,
        velocity: int = 100,
    ) -> str:
        """Add a chord to a MIDI clip.

        Args:
            track_index: Index of the MIDI track (0-based)
            scene_index: Index of the scene/slot (0-based)
            root: Root note MIDI number (e.g. 60 = C4)
            chord_type: Type of chord — major, minor, dim, aug, sus2, sus4, dom7, maj7, min7, dim7
            start: Start position in beats
            duration: Duration in beats
            velocity: Note velocity (1-127)
        """
        intervals = {
            "major": [0, 4, 7],
            "minor": [0, 3, 7],
            "dim": [0, 3, 6],
            "aug": [0, 4, 8],
            "sus2": [0, 2, 7],
            "sus4": [0, 5, 7],
            "dom7": [0, 4, 7, 10],
            "maj7": [0, 4, 7, 11],
            "min7": [0, 3, 7, 10],
            "dim7": [0, 3, 6, 9],
            "min9": [0, 3, 7, 10, 14],
            "maj9": [0, 4, 7, 11, 14],
            "add9": [0, 4, 7, 14],
            "7sus4": [0, 5, 7, 10],
            "power": [0, 7],
        }
        offsets = intervals.get(chord_type.lower())
        if offsets is None:
            available = ", ".join(sorted(intervals.keys()))
            return f"Unknown chord type '{chord_type}'. Available: {available}"

        notes = [
            {"pitch": root + offset, "start": start, "duration": duration, "velocity": velocity}
            for offset in offsets
            if 0 <= root + offset <= 127
        ]
        result = conn.send("add_notes", {
            "track_index": track_index, "scene_index": scene_index, "notes": notes,
        })
        if result["status"] == "success":
            chord_name = f"{_midi_to_name(root)} {chord_type}"
            return f"Added {chord_name} chord ({len(notes)} notes) at beat {start}"
        return result["message"]


def _midi_to_name(pitch: int) -> str:
    """Convert MIDI pitch number to note name (e.g. 60 -> C4)."""
    names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    octave = (pitch // 12) - 1
    note = names[pitch % 12]
    return f"{note}{octave}"
