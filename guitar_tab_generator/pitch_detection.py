from dataclasses import dataclass

import librosa
import numpy as np

MIN_NOTE_DURATION = 0.05  # seconds; shorter segments are treated as noise


@dataclass
class Note:
    start_time: float
    end_time: float
    midi: int
    frequency: float

    @property
    def duration(self) -> float:
        return self.end_time - self.start_time


def detect_notes(
    y: np.ndarray,
    sr: int,
    fmin: str = "E2",
    fmax: str = "E6",
    hop_length: int = 512,
) -> list[Note]:
    """Segment a guitar recording into individual notes with an estimated pitch.

    Onsets split the recording into candidate note segments, and pyin
    (probabilistic YIN) pitch tracking estimates the fundamental frequency of
    each segment. This targets monophonic playing (single notes/lines); chords
    are collapsed to whichever pitch pyin tracks as strongest.
    """
    fmin_hz = librosa.note_to_hz(fmin)
    fmax_hz = librosa.note_to_hz(fmax)

    onset_frames = librosa.onset.onset_detect(
        y=y, sr=sr, hop_length=hop_length, backtrack=True, units="frames"
    )
    onset_times = librosa.frames_to_time(onset_frames, sr=sr, hop_length=hop_length)
    duration = librosa.get_duration(y=y, sr=sr)

    boundaries = list(onset_times) + [duration]
    if not boundaries or boundaries[0] > 0:
        boundaries = [0.0] + boundaries

    f0, voiced_flag, _voiced_prob = librosa.pyin(
        y, fmin=fmin_hz, fmax=fmax_hz, sr=sr, hop_length=hop_length
    )
    times = librosa.times_like(f0, sr=sr, hop_length=hop_length)

    notes = []
    for start, end in zip(boundaries[:-1], boundaries[1:]):
        if end - start < MIN_NOTE_DURATION:
            continue

        in_segment = (times >= start) & (times < end)
        segment_f0 = f0[in_segment]
        segment_voiced = voiced_flag[in_segment]
        valid = segment_f0[segment_voiced & ~np.isnan(segment_f0)]
        if valid.size == 0:
            continue

        frequency = float(np.median(valid))
        midi = int(round(librosa.hz_to_midi(frequency)))
        notes.append(Note(start_time=start, end_time=end, midi=midi, frequency=frequency))

    return notes
