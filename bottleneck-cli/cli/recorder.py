import logging

import numpy as np
import sounddevice as sd

logger = logging.getLogger(__name__)

SAMPLE_RATE = 16_000


def record_until_enter() -> np.ndarray | None:
    """Record microphone audio until the user presses ENTER. Returns PCM int16 array or None."""
    print("Recording... Press ENTER to stop (Ctrl+C to abort).")

    chunks: list[np.ndarray] = []

    def callback(indata, frames, time_info, status):
        if status:
            logger.warning("InputStream status: %s", status)
        chunks.append(indata.copy())

    stream = sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        callback=callback,
    )

    try:
        stream.start()
        try:
            input()
        except KeyboardInterrupt:
            print("\nRecording interrupted.")
    finally:
        try:
            stream.stop()
            stream.close()
        except Exception:
            logger.exception("Error closing audio stream")

    if not chunks:
        return None

    return np.concatenate(chunks, axis=0)
