from .pitch_detection import Note

# Standard tuning, low to high: E2 A2 D3 G3 B3 E4
STANDARD_TUNING = [40, 45, 50, 55, 59, 64]

Position = tuple[int, int]  # (string_index, fret); string_index 0 == low E


def get_positions(
    midi_note: int, max_fret: int = 19, tuning: list[int] = STANDARD_TUNING
) -> list[Position]:
    """All (string_index, fret) combinations that produce ``midi_note``."""
    positions = []
    for string_index, open_midi in enumerate(tuning):
        fret = midi_note - open_midi
        if 0 <= fret <= max_fret:
            positions.append((string_index, fret))
    return positions


def choose_fingerings(
    notes: list[Note],
    tuning: list[int] = STANDARD_TUNING,
    max_fret: int = 19,
    position_weight: float = 0.05,
) -> list[Position | None]:
    """Pick a playable (string, fret) for each note, favoring minimal hand movement.

    Notes with no valid position within ``max_fret`` (out of the instrument's
    range) map to ``None``. Runs of playable notes are solved independently
    with dynamic programming so hand position only has to jump between notes
    that are actually adjacent in time.
    """
    options_per_note = [get_positions(note.midi, max_fret, tuning) for note in notes]
    fingerings: list[Position | None] = [None] * len(notes)

    i = 0
    n = len(notes)
    while i < n:
        if not options_per_note[i]:
            i += 1
            continue
        j = i
        while j < n and options_per_note[j]:
            j += 1
        fingerings[i:j] = _dp_min_movement(options_per_note[i:j], position_weight)
        i = j

    return fingerings


def _dp_min_movement(
    segment_options: list[list[Position]], position_weight: float
) -> list[Position]:
    """Dynamic program over one uninterrupted run of notes.

    Cost is the sum of fret distance traveled between consecutive notes, plus
    a small penalty proportional to fret number so ties resolve toward lower
    (easier) positions on the neck.
    """
    costs: dict[Position, float] = {
        pos: pos[1] * position_weight for pos in segment_options[0]
    }
    backpointers: list[dict[Position, Position]] = [dict()]

    for options in segment_options[1:]:
        next_costs: dict[Position, float] = {}
        next_back: dict[Position, Position] = {}
        for pos in options:
            best_prev, best_cost = min(
                costs.items(), key=lambda item: item[1] + abs(pos[1] - item[0][1])
            )
            next_costs[pos] = best_cost + abs(pos[1] - best_prev[1]) + pos[1] * position_weight
            next_back[pos] = best_prev
        costs = next_costs
        backpointers.append(next_back)

    result: list[Position] = [None] * len(segment_options)  # type: ignore[list-item]
    result[-1] = min(costs, key=costs.get)
    for k in range(len(segment_options) - 1, 0, -1):
        result[k - 1] = backpointers[k][result[k]]
    return result
