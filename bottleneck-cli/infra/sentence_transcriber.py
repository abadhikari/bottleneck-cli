import logging
import re
import tempfile
import wave
from collections.abc import Callable

import numpy as np

from cli.recorder import SAMPLE_RATE

logger = logging.getLogger(__name__)

_MODEL_NAME = "small.en"
_SENTENCE_END = re.compile(r"[.!?]$")


class SentenceTranscriber:
    """Wraps faster-whisper for offline transcription with per-sentence timestamps."""

    def __init__(self, model_name: str = _MODEL_NAME):
        from faster_whisper import WhisperModel

        self._model = WhisperModel(model_name, device="cpu", compute_type="int8")
        self._sample_rate = SAMPLE_RATE

    def transcribe(
        self,
        audio_data: np.ndarray,
        on_progress: Callable[[float], None] | None = None,
    ) -> list[dict]:
        """Return a list of {start, end, text} sentence dicts.

        faster-whisper yields segments lazily as it decodes, so on_progress(fraction)
        is called after each segment using its end time as a proxy for audio processed.
        """
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            with wave.open(tmp.name, "wb") as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(self._sample_rate)
                f.writeframes(audio_data.tobytes())
            wav_path = tmp.name

        total_duration = len(audio_data) / self._sample_rate
        segments, _ = self._model.transcribe(wav_path, language="en", word_timestamps=True)

        words: list = []
        for seg in segments:
            words.extend(seg.words or [])
            if on_progress is not None and total_duration > 0:
                on_progress(min(seg.end / total_duration, 1.0))

        if on_progress is not None:
            on_progress(1.0)

        return _split_into_sentences(words)


def _split_into_sentences(words: list) -> list[dict]:
    """Group word-level timestamps into sentences, split on . ! ? (skipping decimals)."""
    sentences: list[dict] = []
    current: list = []
    for i, word in enumerate(words):
        current.append(word)
        token = word.word.strip()
        if not token or not _SENTENCE_END.search(token):
            continue
        next_word = words[i + 1].word if i + 1 < len(words) else None
        if token.endswith(".") and _looks_like_decimal(token, next_word):
            continue
        sentences.append(_finalize_sentence(current))
        current = []
    if current:
        sentences.append(_finalize_sentence(current))
    return sentences


def _looks_like_decimal(token: str, next_word: str | None) -> bool:
    """True if a trailing '.' is a decimal point (e.g. "3." before "5") rather than a sentence end."""
    return token[:-1].isdigit() and next_word is not None and next_word.strip()[:1].isdigit()


def _finalize_sentence(words: list) -> dict:
    text = "".join(w.word for w in words).strip()
    return {"start": words[0].start, "end": words[-1].end, "text": text}
