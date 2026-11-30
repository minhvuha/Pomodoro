"""Core rules of the Study Timer, shared by the desktop (tkinter) and terminal versions.

Kept free of any GUI code so it can be tested anywhere.
"""

import math

MIN_MINUTES = 0.01      # 0.6 seconds: allows quick tests like 0.05
MAX_MINUTES = 600       # 10 hours
BREAK_DIVISOR = 5       # break = study time / 5


def parse_minutes(text):
    cleaned = (text or "").strip().replace(",", ".")
    if not cleaned:
        raise ValueError("Please enter the study time in minutes.")
    try:
        minutes = float(cleaned)
    except ValueError:
        raise ValueError(f"'{text.strip()}' is not a number. Enter minutes, for example 25.")
    if not math.isfinite(minutes):
        raise ValueError("Please enter a normal number of minutes, for example 25.")
    if minutes < MIN_MINUTES:
        raise ValueError("Study time must be greater than 0 minutes.")
    if minutes > MAX_MINUTES:
        raise ValueError(f"Study time can be at most {MAX_MINUTES} minutes.")
    return minutes


def break_seconds(study_seconds):
    """The break formula: break = study time / 5."""
    return study_seconds / BREAK_DIVISOR


def format_time(seconds):
    seconds = max(0, math.ceil(seconds - 0.001))
    return f"{seconds // 60:02d}:{seconds % 60:02d}"
