import numpy as np

from guitar_tab_generator.pitch_detection import detect_notes

SR = 22050


def _tone(freq: float, duration: float, amplitude: float = 0.8) -> np.ndarray:
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    envelope = np.ones_like(t)
    attack = int(0.01 * SR)
    envelope[:attack] = np.linspace(0, 1, attack)
    return (amplitude * envelope * np.sin(2 * np.pi * freq * t)).astype(np.float32)


def test_detect_notes_recovers_known_pitches():
    # E2, A2, D3 played in sequence with short silence between each note.
    freqs_and_midi = [(82.41, 40), (110.00, 45), (146.83, 50)]
    silence = np.zeros(int(0.05 * SR), dtype=np.float32)

    parts = []
    for freq, _ in freqs_and_midi:
        parts.append(_tone(freq, 0.4))
        parts.append(silence)
    y = np.concatenate(parts)

    notes = detect_notes(y, SR)
    detected_midis = {note.midi for note in notes}

    for _, expected_midi in freqs_and_midi:
        assert expected_midi in detected_midis


def test_detect_notes_returns_empty_for_silence():
    y = np.zeros(int(0.5 * SR), dtype=np.float32)
    assert detect_notes(y, SR) == []
