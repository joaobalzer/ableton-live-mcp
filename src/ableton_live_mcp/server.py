"""
Ableton Live MCP Server
Exposes 100+ tools for controlling Ableton Live through the Model Context Protocol.
"""

import json

from mcp.server.fastmcp import FastMCP

from ableton_live_mcp.connection import AbletonConnection
from ableton_live_mcp.helpers.patterns import (
    BASS_PATTERNS,
    DRUM_PATTERNS,
    GM_DRUMS,
    generate_bassline,
    generate_drum_pattern,
)
from ableton_live_mcp.helpers.scales import (
    PROGRESSIONS,
    SCALES,
    get_scale_notes,
    midi_to_name,
    name_to_midi,
)
from ableton_live_mcp.tools import automation, browser, clips, devices, midi, mixing, scenes, tracks, transport

mcp = FastMCP(
    "AbletonLiveMCP",
    description=(
        "AI-powered control for Ableton Live. "
        "100+ tools for transport, tracks, clips, MIDI editing, devices, "
        "scenes, mixing, automation, browser, and music generation."
    ),
)

conn = AbletonConnection()

# ── Register all tool modules ──────────────────────────────────────────

transport.register(mcp, conn)
tracks.register(mcp, conn)
clips.register(mcp, conn)
midi.register(mcp, conn)
devices.register(mcp, conn)
scenes.register(mcp, conn)
mixing.register(mcp, conn)
automation.register(mcp, conn)
browser.register(mcp, conn)


# ── Music Theory & Generation Tools (registered directly) ─────────────

@mcp.tool()
def ping_ableton() -> str:
    """Check if Ableton Live is connected and responsive."""
    result = conn.send("ping")
    if result["status"] == "success":
        return f"Ableton Live connected! (v{result['result']['version']})"
    return f"Ableton not connected: {result['message']}"


@mcp.tool()
def get_session_info() -> str:
    """Get full session information — tempo, time signature, track count, playing state."""
    result = conn.send("get_session_info")
    if result["status"] == "success":
        return json.dumps(result["result"], indent=2)
    return result["message"]


@mcp.tool()
def list_scales() -> str:
    """List all available musical scales with their intervals."""
    lines = ["Available scales:"]
    for name, intervals in sorted(SCALES.items()):
        lines.append(f"  {name}: {intervals}")
    return "\n".join(lines)


@mcp.tool()
def get_scale(root: str = "C", scale_name: str = "major", octave: int = 4, octaves: int = 1) -> str:
    """Get the notes of a scale.

    Args:
        root: Root note name (e.g. "C", "F#", "Bb")
        scale_name: Scale name (use list_scales to see options)
        octave: Starting octave (default: 4)
        octaves: Number of octaves to generate
    """
    try:
        root_midi = name_to_midi(f"{root}{octave}")
        notes = get_scale_notes(root_midi, scale_name, octaves)
        note_names = [midi_to_name(n) for n in notes]
        return f"{root} {scale_name} scale: {', '.join(note_names)} (MIDI: {notes})"
    except ValueError as e:
        return str(e)


@mcp.tool()
def list_chord_progressions() -> str:
    """List available chord progression presets."""
    lines = ["Available chord progressions:"]
    for name, prog in sorted(PROGRESSIONS.items()):
        degrees = [f"{d[0]}{d[1]}" for d in prog]
        lines.append(f"  {name}: {' → '.join(degrees)}")
    return "\n".join(lines)


@mcp.tool()
def list_drum_patterns() -> str:
    """List all available drum pattern styles."""
    lines = ["Available drum patterns:"]
    for style, pattern in sorted(DRUM_PATTERNS.items()):
        drum_names = list(pattern.keys())
        lines.append(f"  {style}: {', '.join(drum_names)}")
    return "\n".join(lines)


@mcp.tool()
def list_bass_patterns() -> str:
    """List all available bassline pattern styles."""
    return "Available bass patterns: " + ", ".join(sorted(BASS_PATTERNS.keys()))


@mcp.tool()
def generate_drum_beat(
    track_index: int,
    scene_index: int,
    style: str = "house",
    bars: int = 2,
) -> str:
    """Generate a drum beat pattern and write it to a MIDI clip.

    Creates a clip with the drum pattern. Uses General MIDI drum mapping.

    Args:
        track_index: Index of the MIDI track (should have a drum rack/instrument)
        scene_index: Index of the scene/slot
        style: Drum pattern style (house, techno, hip_hop, trap, dnb, jazz, funk, reggaeton, bossa_nova, afrobeat)
        bars: Number of bars to generate (1-8)
    """
    bars = max(1, min(8, bars))
    try:
        notes = generate_drum_pattern(style, bars)
    except ValueError as e:
        return str(e)

    clip_length = bars * 4.0

    # Create clip
    create_result = conn.send("create_clip", {
        "track_index": track_index,
        "scene_index": scene_index,
        "length": clip_length,
        "name": f"{style} drums",
    })
    if create_result["status"] != "success":
        return f"Failed to create clip: {create_result['message']}"

    # Add notes
    add_result = conn.send("set_notes", {
        "track_index": track_index,
        "scene_index": scene_index,
        "notes": notes,
    })
    if add_result["status"] == "success":
        return f"Generated {style} drum pattern ({bars} bars, {len(notes)} hits) at track {track_index}, scene {scene_index}"
    return f"Clip created but failed to add notes: {add_result['message']}"


@mcp.tool()
def generate_bass(
    track_index: int,
    scene_index: int,
    style: str = "house",
    root: str = "C",
    scale_name: str = "minor",
    octave: int = 2,
    bars: int = 2,
) -> str:
    """Generate a bassline pattern and write it to a MIDI clip.

    Args:
        track_index: Index of the MIDI track (should have a bass instrument)
        scene_index: Index of the scene/slot
        style: Bassline style (house, techno, hip_hop, funk, dnb, walking_jazz)
        root: Root note name (e.g. "C", "F#")
        scale_name: Scale to use (minor, major, blues, etc.)
        octave: Bass octave (default: 2)
        bars: Number of bars (1-8)
    """
    bars = max(1, min(8, bars))
    try:
        root_midi = name_to_midi(f"{root}{octave}")
        scale_intervals = SCALES.get(scale_name.lower().replace(" ", "_"))
        if scale_intervals is None:
            return f"Unknown scale: {scale_name}. Use list_scales() to see options."
        notes = generate_bassline(style, root_midi, scale_intervals, bars)
    except ValueError as e:
        return str(e)

    clip_length = bars * 4.0

    create_result = conn.send("create_clip", {
        "track_index": track_index,
        "scene_index": scene_index,
        "length": clip_length,
        "name": f"{style} bass ({root}{scale_name})",
    })
    if create_result["status"] != "success":
        return f"Failed to create clip: {create_result['message']}"

    add_result = conn.send("set_notes", {
        "track_index": track_index,
        "scene_index": scene_index,
        "notes": notes,
    })
    if add_result["status"] == "success":
        return f"Generated {style} bassline in {root} {scale_name} ({bars} bars, {len(notes)} notes)"
    return f"Clip created but failed to add notes: {add_result['message']}"


@mcp.tool()
def generate_chord_progression(
    track_index: int,
    scene_index: int,
    progression: str = "pop",
    root: str = "C",
    octave: int = 4,
    bars_per_chord: float = 1.0,
    velocity: int = 90,
) -> str:
    """Generate a chord progression and write it to a MIDI clip.

    Args:
        track_index: Index of the MIDI track
        scene_index: Index of the scene/slot
        progression: Progression preset name (pop, jazz_251, blues_12bar, sad, epic, lofi, edm, rnb)
        root: Root note name (e.g. "C", "F#")
        octave: Starting octave (default: 4)
        bars_per_chord: Beats per chord (default: 1 bar = 4 beats)
        velocity: Note velocity (1-127)
    """
    prog = PROGRESSIONS.get(progression.lower().replace("-", "_").replace(" ", "_"))
    if prog is None:
        available = ", ".join(sorted(PROGRESSIONS.keys()))
        return f"Unknown progression: {progression}. Available: {available}"

    chord_intervals = {
        "major": [0, 4, 7],
        "minor": [0, 3, 7],
        "dim": [0, 3, 6],
        "aug": [0, 4, 8],
        "dom7": [0, 4, 7, 10],
        "maj7": [0, 4, 7, 11],
        "min7": [0, 3, 7, 10],
        "dim7": [0, 3, 6, 9],
    }

    # Major scale for degree calculation
    major_scale = [0, 2, 4, 5, 7, 9, 11]

    try:
        root_midi = name_to_midi(f"{root}{octave}")
    except ValueError as e:
        return str(e)

    notes = []
    beat_dur = bars_per_chord * 4.0
    for i, (degree, chord_type) in enumerate(prog):
        start = i * beat_dur
        # Get root of chord based on scale degree
        chord_root = root_midi + major_scale[(degree - 1) % 7]
        intervals = chord_intervals.get(chord_type, [0, 4, 7])
        for interval in intervals:
            pitch = chord_root + interval
            if 0 <= pitch <= 127:
                notes.append({
                    "pitch": pitch,
                    "start": start,
                    "duration": beat_dur - 0.1,
                    "velocity": velocity,
                })

    clip_length = len(prog) * beat_dur

    create_result = conn.send("create_clip", {
        "track_index": track_index,
        "scene_index": scene_index,
        "length": clip_length,
        "name": f"{progression} in {root}",
    })
    if create_result["status"] != "success":
        return f"Failed to create clip: {create_result['message']}"

    add_result = conn.send("set_notes", {
        "track_index": track_index,
        "scene_index": scene_index,
        "notes": notes,
    })
    if add_result["status"] == "success":
        return f"Generated {progression} progression in {root} ({len(prog)} chords, {len(notes)} notes)"
    return f"Clip created but failed to add notes: {add_result['message']}"


@mcp.tool()
def note_to_midi(note_name: str) -> str:
    """Convert a note name to its MIDI number.

    Args:
        note_name: Note name with octave (e.g. "C4", "F#3", "Bb5")
    """
    try:
        midi_num = name_to_midi(note_name)
        return f"{note_name} = MIDI {midi_num}"
    except ValueError as e:
        return str(e)


@mcp.tool()
def midi_to_note(midi_number: int) -> str:
    """Convert a MIDI number to its note name.

    Args:
        midi_number: MIDI note number (0-127)
    """
    if 0 <= midi_number <= 127:
        return f"MIDI {midi_number} = {midi_to_name(midi_number)}"
    return "MIDI number must be between 0 and 127"


@mcp.tool()
def get_gm_drum_map() -> str:
    """Get the General MIDI drum mapping (note numbers for each drum sound)."""
    lines = ["General MIDI Drum Map:"]
    for name, pitch in sorted(GM_DRUMS.items(), key=lambda x: x[1]):
        lines.append(f"  {midi_to_name(pitch)} (MIDI {pitch}): {name}")
    return "\n".join(lines)


# ── Entry point ────────────────────────────────────────────────────────

def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
