"""Music theory: scales, chord progressions, and note utilities."""

# Scale intervals (semitones from root)
SCALES: dict[str, list[int]] = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],
    "melodic_minor": [0, 2, 3, 5, 7, 9, 11],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "lydian": [0, 2, 4, 6, 7, 9, 11],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "locrian": [0, 1, 3, 5, 6, 8, 10],
    "pentatonic_major": [0, 2, 4, 7, 9],
    "pentatonic_minor": [0, 3, 5, 7, 10],
    "blues": [0, 3, 5, 6, 7, 10],
    "whole_tone": [0, 2, 4, 6, 8, 10],
    "diminished": [0, 2, 3, 5, 6, 8, 9, 11],
    "chromatic": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
    "hungarian_minor": [0, 2, 3, 6, 7, 8, 11],
    "arabic": [0, 1, 4, 5, 7, 8, 11],
    "japanese": [0, 1, 5, 7, 8],
    "bebop_dominant": [0, 2, 4, 5, 7, 9, 10, 11],
}

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Common chord progressions (scale degree roman numerals)
PROGRESSIONS: dict[str, list[tuple[int, str]]] = {
    "pop": [(1, "major"), (5, "major"), (6, "minor"), (4, "major")],
    "jazz_251": [(2, "min7"), (5, "dom7"), (1, "maj7")],
    "blues_12bar": [
        (1, "dom7"), (1, "dom7"), (1, "dom7"), (1, "dom7"),
        (4, "dom7"), (4, "dom7"), (1, "dom7"), (1, "dom7"),
        (5, "dom7"), (4, "dom7"), (1, "dom7"), (5, "dom7"),
    ],
    "sad": [(6, "minor"), (4, "major"), (1, "major"), (5, "major")],
    "epic": [(1, "major"), (3, "minor"), (4, "major"), (5, "major")],
    "lofi": [(2, "min7"), (5, "dom7"), (1, "maj7"), (6, "min7")],
    "edm": [(6, "minor"), (4, "major"), (1, "major"), (5, "major")],
    "rnb": [(1, "maj7"), (4, "maj7"), (2, "min7"), (5, "dom7")],
}


def midi_to_name(pitch: int) -> str:
    """Convert MIDI pitch to note name (e.g. 60 -> C4)."""
    octave = (pitch // 12) - 1
    note = NOTE_NAMES[pitch % 12]
    return f"{note}{octave}"


def name_to_midi(name: str) -> int:
    """Convert note name to MIDI pitch (e.g. C4 -> 60)."""
    name = name.strip().upper()
    # Parse note and octave
    if len(name) >= 2 and name[1] == "#":
        note_part = name[:2]
        octave_part = name[2:]
    elif len(name) >= 2 and name[1] == "B" and name[0] not in "AB":
        note_part = name[:2]
        octave_part = name[2:]
    else:
        note_part = name[0]
        octave_part = name[1:]

    # Handle flats
    flat_map = {"DB": "C#", "EB": "D#", "FB": "E", "GB": "F#", "AB": "G#", "BB": "A#", "CB": "B"}
    if note_part in flat_map:
        note_part = flat_map[note_part]

    try:
        note_index = NOTE_NAMES.index(note_part)
    except ValueError:
        raise ValueError(f"Unknown note: {note_part}")

    octave = int(octave_part) if octave_part else 4
    return (octave + 1) * 12 + note_index


def get_scale_notes(root: int, scale_name: str, octaves: int = 1) -> list[int]:
    """Get MIDI note numbers for a scale starting from root.

    Args:
        root: Root MIDI note number
        scale_name: Name of the scale (see SCALES dict)
        octaves: Number of octaves to generate
    """
    intervals = SCALES.get(scale_name.lower().replace(" ", "_"))
    if intervals is None:
        raise ValueError(f"Unknown scale: {scale_name}. Available: {', '.join(SCALES.keys())}")

    notes = []
    for octave in range(octaves):
        for interval in intervals:
            pitch = root + interval + (octave * 12)
            if 0 <= pitch <= 127:
                notes.append(pitch)
    return notes
