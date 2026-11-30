Study Flight
A Pomodoro study timer that pairs focus sessions with flight routes, a boarding pass, a satellite-style 3D globe with day/night lighting, and a layover break equal to one-fifth of your study time.
The Problem
Traditional Pomodoro timers count down on a plain screen with generic alarms, making long study blocks feel repetitive and easy to ignore. Study Flight aims to turn focused work sessions and earned breaks into a structured flight-and-layover loop—with clear time rules, an optional terminal timer, a visual globe with real-time day/night shading, and reliable beep and voice notifications when it is time to land or take a break.
How It Works
Study Flight separates core timer math from its interfaces so the desktop app, terminal timer, and unit tests share the same rules:
•	Shared Logic (timer_logic.py): Validates study durations (0.01 to 600 minutes, including comma decimals), computes break duration as study_seconds / 5, and formats countdowns as MM:SS.
•	Desktop Flight Globe (pomodoro_timer.py): Matches study lengths to scheduled or estimated great-circle routes (or lets you pick custom From/To airports), renders a boarding pass, animates a flight across a satellite-style globe shaded by sun_position() from the system clock (with optional -2h/+2h/Now offsets), uses FALLBACK_LAND immediately with background loading for land-110m.json, and plays generated WAV alerts plus spoken announcements on landing and layover completion.
•	Terminal Timer (cli_timer.py): Provides a lightweight CLI countdown supporting --dry-run, interactive re-prompting, and terminal bell notifications.
•	Test Suite (test_timer.py): Runs unittest cases across pure logic, flight geometry/satellite helpers, Tkinter GUI state (when a display is available), and cli_timer.py subprocess execution.
System Architecture Diagram: docs/architecture.png
Note: Save or generate your system diagram image at docs/architecture.png (or update the path in README.md to match your diagram file in the repo) before submitting.
Tech Stack
•	Language: Python 3
•	Libraries: Python Standard Library (tkinter, ttk, unittest, subprocess, wave, struct, math, json, urllib.request, threading, tempfile, shutil, argparse, time, datetime)
•	External Tools: Optional OS audio/speech commands (afplay and say on macOS; winsound and PowerShell System.Speech on Windows; paplay, aplay, play, espeak, or spd-say on Linux) and optional network fetch from cdn.jsdelivr.net for land-110m.json
•	Data Storage: In-memory configuration and runtime state, temporary WAV files in the system temp directory (study_timer_sounds), and an optional cached land-110m.json file alongside pomodoro_timer.py
Setup and Running
1. Prerequisites
•	Python 3.10+ installed.
•	Tkinter (tkinter / python3-tk) if you want to run the desktop GUI (pomodoro_timer.py). On Ubuntu/Debian, if tkinter is missing, install it with:
sudo apt update && sudo apt install -y python3-tk

(On macOS and Windows, tkinter is typically included with standard Python installers.)
2. Clone and Enter the Repo
git clone <your-repo-url>
cd <your-repo-folder>

3. Run the Applications and Tests
•	Run the Desktop App (Study Flight):
python3 pomodoro_timer.py

•	Run the Terminal Timer (cli_timer.py):
python3 cli_timer.py 25 --dry-run

Example output:
Study: 25:00
Break: 05:00  (study time / 5)

•	Run a Short Live CLI Session:
python3 cli_timer.py 0.05

Example output:
Study: 00:03
Break: 00:00  (study time / 5)
Studying  : 00:01   done
Break time: 00:00   done
Break over. Ready for another round!

•	Run the Test Suite:
python3 test_timer.py

Roadmap
☑ Build shared core rules (parse_minutes, break_seconds, format_time) in timer_logic.py
☑ Build terminal timer (cli_timer.py) with --dry-run, input validation, and countdown loop
☑ Build desktop Study Flight UI with duration controls, route matching, custom airport selection, and boarding pass view
☑ Add built-in FALLBACK_LAND and land-110m.json loader so continents always render
☑ Add satellite terrain styling, PC-clock day/night shading, and -2h/+2h/Now sun-clock controls
☑ Add generated WAV alarm tones and spoken voice alerts for landing and layover completion
☑ Expand test_timer.py to cover logic, flight/satellite helpers, GUI workflows, and CLI subprocesses
☐ Add and commit system architecture diagram image (docs/architecture.png)
☐ Record and link the 4-minute demo video walkthrough
☐ Polish satellite terrain detail and expand automated test coverage
Demo
4-Minute Video Walkthrough: Watch the Demo Video (<your-video-link-here>)
(Replace <your-video-link-here> with your uploaded video URL once recorded.)
<img width="475" height="663" alt="image" src="https://github.com/user-attachments/assets/884a0bf6-96bf-4dce-89c2-a587e5ebc96d" />
