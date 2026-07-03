from .fretboard import Position
from .pitch_detection import Note

# Display order, top to bottom, matching conventional tab notation.
STRING_LABELS = ["e", "B", "G", "D", "A", "E"]

_MAX_REST_COLUMNS = 8
_DEFAULT_UNIT = 0.25
_MIN_UNIT = 0.05


def render_tab(
    notes: list[Note],
    fingerings: list[Position | None],
    line_width: int = 60,
) -> str:
    """Render detected notes and their fingerings as ASCII guitar tab."""
    events = [
        (note.start_time, 5 - string_index, fret)
        for note, fingering in zip(notes, fingerings)
        if fingering is not None
        for string_index, fret in [fingering]
    ]
    if not events:
        return ""

    events.sort(key=lambda event: event[0])
    unit = _estimate_unit(events)
    columns = _build_columns(events, unit)
    row_strings = _render_columns(columns)
    return _wrap_rows(row_strings, line_width)


def _estimate_unit(events: list[tuple[float, int, int]]) -> float:
    times = [t for t, _, _ in events]
    deltas = [t2 - t1 for t1, t2 in zip(times, times[1:]) if t2 - t1 > 1e-6]
    return max(min(deltas) if deltas else _DEFAULT_UNIT, _MIN_UNIT)


def _build_columns(
    events: list[tuple[float, int, int]], unit: float
) -> list[dict[int, int]]:
    columns: list[dict[int, int]] = []
    prev_time = None
    for time, row, fret in events:
        if prev_time is not None:
            rest_columns = int(round((time - prev_time) / unit)) - 1
            rest_columns = max(0, min(rest_columns, _MAX_REST_COLUMNS))
            columns.extend({} for _ in range(rest_columns))
        columns.append({row: fret})
        prev_time = time
    return columns


def _render_columns(columns: list[dict[int, int]]) -> list[str]:
    row_strings = ["" for _ in range(6)]
    for column in columns:
        width = max((len(str(fret)) for fret in column.values()), default=1)
        for row in range(6):
            if row in column:
                row_strings[row] += str(column[row]).ljust(width, "-")
            else:
                row_strings[row] += "-" * width
            row_strings[row] += "-"
    return row_strings


def _wrap_rows(row_strings: list[str], line_width: int) -> str:
    total_length = len(row_strings[0])
    blocks = []
    for start in range(0, total_length, line_width):
        block_lines = [
            f"{label}|{row[start:start + line_width]}|"
            for label, row in zip(STRING_LABELS, row_strings)
        ]
        blocks.append("\n".join(block_lines))
    return "\n\n".join(blocks)
