"""Tests for music theory helpers."""

import pytest

from ableton_live_mcp.helpers.patterns import (
    BASS_PATTERNS,
    DRUM_PATTERNS,
    generate_bassline,
    generate_drum_pattern,
)
from ableton_live_mcp.helpers.scales import (
    SCALES,
    get_scale_notes,
    midi_to_name,
    name_to_midi,
)


class TestNoteConversion:
    def test_midi_to_name_c4(self):
        assert midi_to_name(60) == "C4"

    def test_midi_to_name_a4(self):
        assert midi_to_name(69) == "A4"

    def test_midi_to_name_lowest(self):
        assert midi_to_name(0) == "C-1"

    def test_midi_to_name_highest(self):
        assert midi_to_name(127) == "G9"

    def test_name_to_midi_c4(self):
        assert name_to_midi("C4") == 60

    def test_name_to_midi_a4(self):
        assert name_to_midi("A4") == 69

    def test_name_to_midi_sharp(self):
        assert name_to_midi("F#3") == 54

    def test_name_to_midi_case_insensitive(self):
        assert name_to_midi("c4") == 60

    def test_roundtrip(self):
        for midi_num in [0, 36, 48, 60, 72, 84, 127]:
            name = midi_to_name(midi_num)
            assert name_to_midi(name) == midi_num

    def test_invalid_note(self):
        with pytest.raises(ValueError):
            name_to_midi("X4")


class TestScales:
    def test_c_major_scale(self):
        notes = get_scale_notes(60, "major")
        assert notes == [60, 62, 64, 65, 67, 69, 71]

    def test_a_minor_scale(self):
        notes = get_scale_notes(69, "minor")
        assert notes == [69, 71, 72, 74, 76, 77, 79]

    def test_two_octaves(self):
        notes = get_scale_notes(60, "major", octaves=2)
        assert len(notes) == 14
        assert notes[7] == 72  # C5

    def test_pentatonic(self):
        notes = get_scale_notes(60, "pentatonic_major")
        assert len(notes) == 5

    def test_blues_scale(self):
        notes = get_scale_notes(60, "blues")
        assert len(notes) == 6

    def test_unknown_scale(self):
        with pytest.raises(ValueError, match="Unknown scale"):
            get_scale_notes(60, "nonexistent")

    def test_all_scales_valid(self):
        for scale_name in SCALES:
            notes = get_scale_notes(60, scale_name)
            assert len(notes) > 0
            assert all(0 <= n <= 127 for n in notes)


class TestDrumPatterns:
    def test_generate_house(self):
        notes = generate_drum_pattern("house")
        assert len(notes) > 0
        assert all("pitch" in n and "start" in n and "duration" in n and "velocity" in n for n in notes)

    def test_generate_multiple_bars(self):
        notes_1 = generate_drum_pattern("techno", bars=1)
        notes_4 = generate_drum_pattern("techno", bars=4)
        assert len(notes_4) == len(notes_1) * 4

    def test_all_styles_valid(self):
        for style in DRUM_PATTERNS:
            notes = generate_drum_pattern(style)
            assert len(notes) > 0

    def test_unknown_style(self):
        with pytest.raises(ValueError, match="Unknown drum style"):
            generate_drum_pattern("nonexistent")

    def test_note_ranges(self):
        for style in DRUM_PATTERNS:
            notes = generate_drum_pattern(style)
            for n in notes:
                assert 0 <= n["pitch"] <= 127
                assert n["start"] >= 0
                assert n["duration"] > 0
                assert 1 <= n["velocity"] <= 127


class TestBassPatterns:
    def test_generate_house_bass(self):
        notes = generate_bassline("house", root=36)
        assert len(notes) > 0

    def test_generate_multiple_bars(self):
        notes_1 = generate_bassline("funk", bars=1)
        notes_2 = generate_bassline("funk", bars=2)
        assert len(notes_2) == len(notes_1) * 2

    def test_all_styles_valid(self):
        for style in BASS_PATTERNS:
            notes = generate_bassline(style)
            assert len(notes) > 0

    def test_unknown_style(self):
        with pytest.raises(ValueError, match="Unknown bass style"):
            generate_bassline("nonexistent")

    def test_custom_scale(self):
        notes = generate_bassline("house", root=36, scale_intervals=[0, 2, 4, 5, 7, 9, 11])
        assert len(notes) > 0
        for n in notes:
            assert 0 <= n["pitch"] <= 127
