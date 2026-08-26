"""Manual visual check for the spinner/progress-bar UI. Run directly: python scripts/demo_spinner.py"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bottleneck-cli"))

from cli.spinner import ProgressBar, typewriter_spinner


def demo_typewriter() -> None:
    print("typewriter_spinner demo (5s)...")
    with typewriter_spinner(["transcribing ..."]):
        time.sleep(5)


def demo_progress_bar() -> None:
    print("ProgressBar demo...")
    render = ProgressBar()
    for i in range(1, 21):
        render(i / 20)
        time.sleep(0.3)
    print()


if __name__ == "__main__":
    demo_typewriter()
    demo_progress_bar()
