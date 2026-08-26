import itertools
import sys
import threading
import time
from contextlib import contextmanager

from cli.colors import dim, success


class ProgressBar:
    """Callable that renders an in-place, colored progress bar with ETA to stderr.

    fraction is audio-processed / audio-duration; ETA is derived from elapsed time so far.
    """

    def __init__(self, width: int = 24):
        self._width = width
        self._start = time.monotonic()

    def __call__(self, fraction: float) -> None:
        fraction = max(0.0, min(fraction, 1.0))
        filled = int(self._width * fraction)
        bar = success("█" * filled) + dim("█" * (self._width - filled))

        eta = ""
        elapsed = time.monotonic() - self._start
        if 0 < fraction < 1.0:
            eta = f"  eta {elapsed * (1 - fraction) / fraction:4.1f}s"

        end = "\n" if fraction >= 1.0 else ""
        sys.stderr.write(f"\r  transcribing [{bar}] {fraction * 100:5.1f}%{eta}{end}")
        sys.stderr.flush()


@contextmanager
def typewriter_spinner(messages: list[str], speed: float = 0.05, pause: float = 0.3):
    stop_event = threading.Event()

    def build_prefixes():
        total_prefixes = [""]
        for message in messages:
            prefixes = [""]
            buffer = []
            for letter in message:
                buffer.append(letter)
                prefixes.append("".join(buffer))
            total_prefixes += prefixes + prefixes[::-1]
        return total_prefixes

    def _run() -> None:
        full_messages = set(messages)
        prefixes = build_prefixes()
        symbols = itertools.cycle(prefixes)
        stream = sys.stderr

        while not stop_event.is_set():
            symbol = next(symbols)
            stream.write(f"\r{symbol}")
            stream.flush()
            time.sleep(speed)
            if symbol in full_messages:
                time.sleep(pause)
            stream.write("\r\033[K")
            stream.flush()

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()

    try:
        yield
    finally:
        stop_event.set()
        thread.join()
