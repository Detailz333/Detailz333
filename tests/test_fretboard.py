from guitar_tab_generator.fretboard import STANDARD_TUNING, choose_fingerings, get_positions
from guitar_tab_generator.pitch_detection import Note


def test_get_positions_open_string():
    assert (0, 0) in get_positions(40)  # open low E


def test_get_positions_out_of_range():
    assert get_positions(20) == []


def test_get_positions_respects_max_fret():
    positions = get_positions(45, max_fret=0)
    assert positions == [(1, 0)]


def test_choose_fingerings_produces_valid_positions():
    notes = [Note(0, 1, 45, 110.0), Note(1, 2, 47, 123.47), Note(2, 3, 43, 97.99)]
    fingerings = choose_fingerings(notes)
    assert all(f is not None for f in fingerings)
    for note, (string_index, fret) in zip(notes, fingerings):
        assert STANDARD_TUNING[string_index] + fret == note.midi


def test_choose_fingerings_prefers_same_string_over_open_string_jump():
    # A2 (45) then B2 (47): staying on the A string (fret 0 -> 2) is a smaller
    # move than jumping to the D string open position, so the DP should keep
    # both notes on the same string.
    notes = [Note(0, 1, 45, 110.0), Note(1, 2, 47, 123.47)]
    fingerings = choose_fingerings(notes)
    assert fingerings[0][0] == fingerings[1][0]


def test_choose_fingerings_handles_out_of_range_notes():
    notes = [Note(0, 1, 45, 110.0), Note(1, 2, 20, 30.0), Note(2, 3, 47, 123.47)]
    fingerings = choose_fingerings(notes)
    assert fingerings[1] is None
    assert fingerings[0] is not None
    assert fingerings[2] is not None
