import argparse
import sys

from .audio_io import load_audio
from .fretboard import choose_fingerings
from .pitch_detection import detect_notes
from .tab_renderer import render_tab


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate ASCII guitar tablature from a recorded guitar performance."
    )
    parser.add_argument("audio_file", help="Path to a guitar recording (wav, mp3, flac, etc.)")
    parser.add_argument("-o", "--output", help="Write the tab to this file instead of stdout")
    parser.add_argument(
        "--max-fret", type=int, default=19, help="Highest fret to consider (default: 19)"
    )
    parser.add_argument(
        "--line-width", type=int, default=60, help="Columns per tab line block (default: 60)"
    )
    args = parser.parse_args(argv)

    y, sr = load_audio(args.audio_file)
    notes = detect_notes(y, sr)
    if not notes:
        print("No notes detected in the given audio.", file=sys.stderr)
        return 1

    fingerings = choose_fingerings(notes, max_fret=args.max_fret)
    tab = render_tab(notes, fingerings, line_width=args.line_width)
    if not tab:
        print("Detected notes but none were within playable fret range.", file=sys.stderr)
        return 1

    if args.output:
        with open(args.output, "w") as f:
            f.write(tab + "\n")
    else:
        print(tab)
    return 0


if __name__ == "__main__":
    sys.exit(main())
