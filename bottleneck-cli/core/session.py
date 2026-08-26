from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
import soundfile as sf

from cli.recorder import SAMPLE_RATE

SESSIONS_DIR = Path.home() / ".bottleneck" / "sessions"


@dataclass
class Session:
    name: str
    directory: Path
    started_at: datetime

    @classmethod
    def create(cls, name: str) -> "Session":
        slug = name.lower().replace(" ", "-")
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        directory = SESSIONS_DIR / f"{timestamp}-{slug}"
        directory.mkdir(parents=True, exist_ok=True)
        return cls(name=name, directory=directory, started_at=datetime.now())

    def save_audio(self, audio_data: np.ndarray) -> Path:
        path = self.directory / "audio.flac"
        sf.write(str(path), audio_data, SAMPLE_RATE, subtype="PCM_16", format="FLAC")
        return path

    def save_transcript(self, segments: list[dict]) -> Path:
        path = self.directory / "transcript.txt"
        lines = [f"[{self._fmt(s['start'])} → {self._fmt(s['end'])}] {s['text']}" for s in segments]
        path.write_text("\n".join(lines) + "\n")
        return path

    def save_analysis_prompt(self, segments: list[dict]) -> Path:
        from core.prompts import build_analysis_prompt

        path = self.directory / "analysis_prompt.txt"
        path.write_text(build_analysis_prompt(self.name, segments))
        return path

    @staticmethod
    def _fmt(seconds: float) -> str:
        m, s = divmod(int(seconds), 60)
        return f"{m:02d}:{s:02d}"
