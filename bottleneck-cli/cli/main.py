import argparse
import logging

from cli.colors import dim, error, success, warn
from cli.recorder import record_until_enter
from cli.spinner import ProgressBar
from core.session import Session
from infra.logging_config import init_logging
from infra.sentence_transcriber import SentenceTranscriber

logger = logging.getLogger(__name__)


def cmd_start(args: argparse.Namespace) -> int:
    session = Session.create(args.session_name)
    print(f"\n{success('bottleneck')} session: {args.session_name}")
    print(dim(f"  saving to: {session.directory}\n"))

    audio_data = record_until_enter()
    if audio_data is None:
        print(error("No audio captured. Session discarded."))
        return 1

    audio_path = session.save_audio(audio_data)
    print(success(f"  audio saved → {audio_path.name}"))

    try:
        transcriber = SentenceTranscriber()
        segments = transcriber.transcribe(audio_data, on_progress=ProgressBar())
    except Exception:
        logger.exception("Transcription failed")
        print(error("Transcription failed. Audio is saved — you can retry manually."))
        return 1

    if not segments:
        print(warn("  no speech detected in audio."))

    transcript_path = session.save_transcript(segments)
    prompt_path = session.save_analysis_prompt(segments)

    print(success(f"  transcript  → {transcript_path.name}"))
    print(success(f"  prompt      → {prompt_path.name}"))
    print(dim(f"\n  Paste {prompt_path} into ChatGPT to get your diagnosis.\n"))
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="bottleneck",
        description="Voice-based thinking debugger.",
    )
    parser.add_argument("--verbose", "-v", action="store_true")
    parser.add_argument("--debug", "-d", action="store_true")

    sub = parser.add_subparsers(dest="command", required=True)

    start_p = sub.add_parser("start", help="Start a new recording session")
    start_p.add_argument("session_name", help='e.g. "leetcode session"')

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    init_logging(verbose=args.verbose, debug=args.debug)

    if args.command == "start":
        return cmd_start(args)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
