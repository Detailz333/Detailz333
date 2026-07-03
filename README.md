# guitar-tab-generator

Generate ASCII guitar tablature from a recorded guitar performance.

Given a `.wav`/`.mp3`/`.flac` recording of a guitar, this tool:

1. Detects note onsets and estimates the pitch of each note (via [librosa](https://librosa.org)'s onset detection and pyin pitch tracking).
2. Chooses a playable fret/string position for each note using standard tuning (E A D G B E), minimizing hand movement across the neck via dynamic programming.
3. Renders the result as ASCII tab.

This targets **monophonic** playing (single-note lines, riffs, melodies). Chords and heavily overdriven/polyphonic audio are not reliably supported, since pitch tracking assumes one dominant fundamental frequency at a time.

## Install

```bash
pip install -e .
```

## Usage

```bash
python -m guitar_tab_generator path/to/recording.wav
```

or, after installing:

```bash
guitar-tab-generator path/to/recording.wav
```

Options:

- `-o/--output FILE` — write the tab to a file instead of stdout.
- `--max-fret N` — highest fret considered when choosing positions (default 19).
- `--line-width N` — columns per rendered tab block (default 60).

Example output:

```
e|------------0-------|
B|----------0---3-----|
G|--------0-------4-4-|
D|----0---------------|
A|--0-----------------|
E|0-------------------|
```

## How it works

- `audio_io.py` loads and resamples the input audio.
- `pitch_detection.py` splits the signal into note segments at detected onsets and estimates each segment's pitch with pyin.
- `fretboard.py` maps each MIDI pitch to every valid (string, fret) combination in standard tuning, then picks a sequence that minimizes total fret movement between consecutive notes.
- `tab_renderer.py` lays the chosen positions out as ASCII tab, spacing columns by the time between notes.

## Development

```bash
pip install -r requirements-dev.txt
pytest
```
