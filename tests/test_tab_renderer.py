from guitar_tab_generator.pitch_detection import Note
from guitar_tab_generator.tab_renderer import render_tab


def test_render_tab_basic_two_notes():
    notes = [Note(0.0, 0.5, 40, 82.41), Note(0.5, 1.0, 45, 110.0)]
    fingerings = [(0, 0), (1, 0)]
    tab = render_tab(notes, fingerings)
    lines = tab.splitlines()
    assert lines == [
        "e|----|",
        "B|----|",
        "G|----|",
        "D|----|",
        "A|--0-|",
        "E|0---|",
    ]


def test_render_tab_inserts_rest_columns_and_handles_multidigit_frets():
    notes = [
        Note(0.0, 0.5, 40, 82.41),
        Note(1.0, 1.5, 40, 82.41),
        Note(1.5, 2.0, 52, 130.8),
    ]
    fingerings = [(0, 0), (0, 12), (0, 12)]
    tab = render_tab(notes, fingerings)
    assert tab.splitlines()[-1] == "E|0---12-12-|"


def test_render_tab_skips_notes_without_a_fingering():
    notes = [Note(0.0, 0.5, 40, 82.41)]
    fingerings = [None]
    assert render_tab(notes, fingerings) == ""


def test_render_tab_wraps_long_lines():
    notes = [Note(float(i), float(i) + 1, 40, 82.41) for i in range(30)]
    fingerings = [(0, 0)] * 30
    tab = render_tab(notes, fingerings, line_width=10)
    blocks = tab.split("\n\n")
    assert len(blocks) > 1
    for block in blocks:
        for line in block.splitlines():
            content = line.split("|")[1]
            assert len(content) <= 10
