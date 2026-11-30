#!/usr/bin/env python3
"""Study Timer for the terminal (no window needed, works anywhere Python runs).

Usage:
    python3 cli_timer.py 25            study 25 min, then an automatic 5 min break
    python3 cli_timer.py               asks you for the study time
    python3 cli_timer.py 25 --dry-run  only print the plan, do not wait
"""

import argparse
import sys
import time

from timer_logic import break_seconds, format_time, parse_minutes


def countdown(label, seconds):
    end = time.monotonic() + seconds
    while True:
        left = end - time.monotonic()
        if left <= 0:
            break
        print(f"\r{label}: {format_time(left)}   ", end="", flush=True)
        time.sleep(min(0.25, left))
    print(f"\r{label}: 00:00   done")
    print("\a", end="", flush=True)           # terminal bell


def ask_for_minutes():
    """Keep asking until the input is valid. Returns None if input ends (Ctrl+D)."""
    while True:
        try:
            text = input("Study time in minutes: ")
        except EOFError:
            return None
        try:
            return parse_minutes(text)
        except ValueError as err:
            print(f"  {err}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Study timer: break = study time / 5")
    parser.add_argument("minutes", nargs="?", help="study time in minutes (decimals allowed)")
    parser.add_argument("--dry-run", action="store_true", help="print the plan and exit")
    args = parser.parse_args(argv)

    if args.minutes is None:
        minutes = ask_for_minutes()
        if minutes is None:
            print("No study time given. Exiting.", file=sys.stderr)
            return 1
    else:
        try:
            minutes = parse_minutes(args.minutes)
        except ValueError as err:
            print(f"Error: {err}", file=sys.stderr)
            return 2

    study = minutes * 60
    rest = break_seconds(study)
    print(f"Study: {format_time(study)}")
    print(f"Break: {format_time(rest)}  (study time / 5)")
    if args.dry_run:
        return 0

    try:
        countdown("Studying  ", study)
        countdown("Break time", rest)
    except KeyboardInterrupt:
        print("\nStopped. See you next time!")
        return 130
    print("Break over. Ready for another round!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
