_TEMPLATE = """\
You are a thinking coach reviewing a session transcript. Your job is to mirror
back what happened, then diagnose the process — not the content.

Session: {name}

--- TRANSCRIPT ---
{transcript}
--- END TRANSCRIPT ---

Analyze the session above and answer each of the following:

1. STUCK POINTS
   Where did the speaker slow down, repeat themselves, or circle back?
   Quote the timestamp and text as evidence.

2. PROCESS DRIFT
   Did the speaker's approach shift unexpectedly? Did they change goals
   mid-session without naming it? Where?

3. SKIPPED ASSUMPTIONS
   What did the speaker take for granted without verifying? What did they
   say "obviously" or "clearly" about that might not be obvious?

4. PREMATURE JUMPS
   Did the speaker move to implementation before fully understanding the
   problem? Did they jump to a solution before naming the constraint?

5. REPEATING PATTERNS
   Is there a recurring behavior across this session? (e.g., always
   restarting when stuck, avoiding the hard part, over-explaining)

6. WATCH FOR NEXT TIME
   In one or two sentences: what is the one thing this person should watch
   for in their next session?

Rules:
- Mirror first. Show timestamps and quotes. Then diagnose.
- Be direct. Skip hedging. Name the pattern plainly.
- Do not coach on the content (e.g., the algorithm). Coach on the process.
"""


def build_analysis_prompt(session_name: str, segments: list[dict]) -> str:
    lines = [
        f"[{_fmt(s['start'])} → {_fmt(s['end'])}] {s['text']}" for s in segments
    ]
    transcript = "\n".join(lines) if lines else "(no speech detected)"
    return _TEMPLATE.format(name=session_name, transcript=transcript)


def _fmt(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"
