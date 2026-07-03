import librosa
import numpy as np


def load_audio(path: str, target_sr: int = 22050) -> tuple[np.ndarray, int]:
    """Load an audio file as a mono waveform resampled to ``target_sr``."""
    y, sr = librosa.load(path, sr=target_sr, mono=True)
    return y, sr
