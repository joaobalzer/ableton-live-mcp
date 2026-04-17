"""Drum pattern and bassline generators for common music styles."""

# Standard General MIDI drum map
GM_DRUMS = {
    "kick": 36,
    "snare": 38,
    "rimshot": 37,
    "clap": 39,
    "closed_hat": 42,
    "open_hat": 46,
    "pedal_hat": 44,
    "low_tom": 41,
    "mid_tom": 47,
    "high_tom": 50,
    "crash": 49,
    "ride": 51,
    "ride_bell": 53,
    "tambourine": 54,
    "cowbell": 56,
    "shaker": 70,
    "conga_high": 63,
    "conga_low": 64,
}

# Drum patterns: each is a dict mapping drum name to list of (start_beat, velocity) tuples
# Patterns are 4 beats (1 bar in 4/4)
DRUM_PATTERNS: dict[str, dict[str, list[tuple[float, int]]]] = {
    "house": {
        "kick": [(0, 120), (1, 120), (2, 120), (3, 120)],
        "clap": [(1, 100), (3, 100)],
        "closed_hat": [(i * 0.5, 90 if i % 2 == 0 else 70) for i in range(8)],
        "open_hat": [(0.5, 60), (1.5, 60), (2.5, 60), (3.5, 60)],
    },
    "techno": {
        "kick": [(0, 127), (1, 127), (2, 127), (3, 127)],
        "clap": [(1, 110), (3, 110)],
        "closed_hat": [(i * 0.25, 80 + (i % 4) * 5) for i in range(16)],
        "ride": [(0.5, 50), (1.5, 50), (2.5, 50), (3.5, 50)],
    },
    "hip_hop": {
        "kick": [(0, 120), (0.75, 100), (2, 115), (2.5, 90)],
        "snare": [(1, 110), (3, 110)],
        "closed_hat": [(i * 0.25, 70 + (i % 3) * 10) for i in range(16)],
        "open_hat": [(1.75, 60), (3.75, 55)],
    },
    "trap": {
        "kick": [(0, 127), (0.75, 100), (2.25, 110)],
        "snare": [(1, 115), (3, 115)],
        "closed_hat": [
            (i * 0.125, 60 + (i % 4) * 10) for i in range(32)
        ],
        "open_hat": [(1.875, 80), (3.875, 75)],
    },
    "dnb": {
        "kick": [(0, 127), (2.5, 110)],
        "snare": [(1, 120), (3, 120)],
        "closed_hat": [(i * 0.25, 75 + (i % 2) * 15) for i in range(16)],
        "ride": [(0, 60), (1, 55), (2, 60), (3, 55)],
    },
    "jazz": {
        "ride": [(0, 90), (0.667, 60), (1, 80), (1.667, 55), (2, 90), (2.667, 60), (3, 80), (3.667, 55)],
        "kick": [(0, 80), (2.5, 70)],
        "pedal_hat": [(1, 60), (3, 60)],
        "snare": [(2.667, 50)],
    },
    "funk": {
        "kick": [(0, 120), (0.75, 90), (2, 110), (3.5, 85)],
        "snare": [(1, 110), (3, 110), (3.75, 70)],
        "closed_hat": [(i * 0.25, 85 if i % 2 == 0 else 65) for i in range(16)],
        "open_hat": [(1.5, 70)],
    },
    "reggaeton": {
        "kick": [(0, 120), (2, 120)],
        "snare": [(0.75, 110), (1.75, 110), (2.75, 110), (3.75, 110)],
        "closed_hat": [(i * 0.5, 80) for i in range(8)],
        "rimshot": [(1, 90), (3, 90)],
    },
    "bossa_nova": {
        "kick": [(0, 90), (1.5, 80), (3, 85)],
        "rimshot": [(0, 70), (0.75, 65), (1.5, 70), (2, 65), (3, 70), (3.75, 65)],
        "closed_hat": [(i * 0.5, 60) for i in range(8)],
        "shaker": [(i * 0.25, 40 + (i % 4) * 5) for i in range(16)],
    },
    "afrobeat": {
        "kick": [(0, 110), (1.5, 90), (2.75, 100)],
        "snare": [(1, 100), (3, 105)],
        "closed_hat": [(i * 0.25, 75 + (i % 3) * 8) for i in range(16)],
        "open_hat": [(0.5, 65), (2.5, 60)],
        "conga_high": [(0.25, 70), (1.25, 65), (2.25, 70), (3.25, 65)],
        "conga_low": [(0, 75), (1.75, 70), (3.5, 70)],
    },
}


# Bassline patterns: list of (start_beat, scale_degree, octave_offset, duration, velocity)
BASS_PATTERNS: dict[str, list[tuple[float, int, int, float, int]]] = {
    "house": [
        (0, 1, 0, 0.5, 110), (0.5, 1, 0, 0.25, 80),
        (1, 5, -1, 0.5, 100), (1.75, 3, 0, 0.25, 90),
        (2, 1, 0, 0.5, 110), (2.5, 1, 0, 0.25, 80),
        (3, 4, 0, 0.5, 100), (3.5, 5, -1, 0.5, 90),
    ],
    "techno": [
        (0, 1, 0, 0.25, 120), (0.5, 1, 0, 0.25, 100),
        (1, 1, 0, 0.25, 120), (1.5, 3, 0, 0.25, 90),
        (2, 1, 0, 0.25, 120), (2.5, 5, -1, 0.25, 100),
        (3, 1, 0, 0.25, 120), (3.75, 7, -1, 0.25, 80),
    ],
    "hip_hop": [
        (0, 1, 0, 1.0, 110),
        (1.5, 5, -1, 0.5, 90),
        (2, 1, 0, 0.75, 105),
        (3, 4, 0, 0.5, 95),
        (3.5, 3, 0, 0.5, 85),
    ],
    "funk": [
        (0, 1, 0, 0.25, 120), (0.5, 1, 0, 0.125, 80),
        (0.75, 3, 0, 0.25, 100), (1, 4, 0, 0.25, 110),
        (1.5, 5, 0, 0.25, 100), (2, 1, 0, 0.25, 120),
        (2.5, 1, -1, 0.125, 80), (2.75, 7, -1, 0.25, 95),
        (3, 1, 0, 0.5, 110), (3.5, 5, -1, 0.5, 100),
    ],
    "dnb": [
        (0, 1, 0, 0.5, 120),
        (1, 5, -1, 0.25, 100),
        (1.5, 1, 0, 0.25, 110),
        (2, 3, 0, 0.5, 100),
        (2.75, 4, 0, 0.25, 90),
        (3, 5, 0, 0.5, 105),
        (3.75, 7, -1, 0.25, 80),
    ],
    "walking_jazz": [
        (0, 1, 0, 1.0, 90),
        (1, 3, 0, 1.0, 80),
        (2, 5, 0, 1.0, 85),
        (3, 7, 0, 1.0, 80),
    ],
}


def generate_drum_pattern(
    style: str,
    bars: int = 1,
    note_length: float = 0.25,
) -> list[dict]:
    """Generate a drum pattern as a list of MIDI note dicts.

    Args:
        style: Pattern style name (house, techno, hip_hop, trap, etc.)
        bars: Number of bars to generate
        note_length: Default note duration in beats

    Returns:
        List of note dicts: [{"pitch": 36, "start": 0.0, "duration": 0.25, "velocity": 120}, ...]
    """
    pattern = DRUM_PATTERNS.get(style.lower().replace("-", "_").replace(" ", "_"))
    if pattern is None:
        raise ValueError(f"Unknown drum style: {style}. Available: {', '.join(DRUM_PATTERNS.keys())}")

    notes = []
    for bar in range(bars):
        offset = bar * 4.0
        for drum_name, hits in pattern.items():
            pitch = GM_DRUMS.get(drum_name, 36)
            for start, velocity in hits:
                notes.append({
                    "pitch": pitch,
                    "start": offset + start,
                    "duration": note_length,
                    "velocity": velocity,
                })
    return notes


def generate_bassline(
    style: str,
    root: int = 36,
    scale_intervals: list[int] | None = None,
    bars: int = 1,
) -> list[dict]:
    """Generate a bassline pattern as a list of MIDI note dicts.

    Args:
        style: Bassline style name
        root: Root MIDI note for the bass (default: C2 = 36)
        scale_intervals: Scale intervals to use (default: minor scale)
        bars: Number of bars to generate

    Returns:
        List of note dicts
    """
    pattern = BASS_PATTERNS.get(style.lower().replace("-", "_").replace(" ", "_"))
    if pattern is None:
        raise ValueError(f"Unknown bass style: {style}. Available: {', '.join(BASS_PATTERNS.keys())}")

    if scale_intervals is None:
        scale_intervals = [0, 2, 3, 5, 7, 8, 10]  # Minor scale

    notes = []
    for bar in range(bars):
        offset = bar * 4.0
        for start, degree, oct_offset, duration, velocity in pattern:
            # degree is 1-indexed, convert to 0-indexed
            scale_idx = (degree - 1) % len(scale_intervals)
            pitch = root + scale_intervals[scale_idx] + (oct_offset * 12)
            if 0 <= pitch <= 127:
                notes.append({
                    "pitch": pitch,
                    "start": offset + start,
                    "duration": duration,
                    "velocity": velocity,
                })
    return notes
