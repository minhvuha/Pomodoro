Study Timer

A Pomodoro-style study timer that automatically gives you a break equal to one fifth of your study time.

The Problem

Most study timers use a fixed schedule (for example 25 minutes of work and 5 minutes of rest), which does not fit every student or every task. Sometimes you need a 50-minute deep-focus block, and a fixed 5-minute break is too short; sometimes you only have 10 minutes, and a fixed break is too long.

The aim of this project is a timer where you choose the study time and the break is calculated for you:

break = study time / 5

It should also work on the devices students actually use, so there is a web version that works on phones, iPads and laptops, and a desktop version written in Python.

How It Works
You type how many minutes you want to study (or tap a preset: 15, 25, 45, 60) and press Start.
The input is checked (it must be a number greater than 0, up to 600 minutes).
The study countdown runs, with a circular progress ring.
When it reaches zero, the app beeps and calculates the break (study time / 5).
The break countdown starts automatically.
When the break ends, the app beeps again, adds one to the "Sessions completed" counter, and goes back to idle, ready for the next round.

You can pause, resume and reset at any time.

System diagram

The countdown is based on the system clock (not on counting ticks), so it stays accurate even if the browser tab is in the background. There is no server and no database: everything runs locally in memory.

Tech Stack
Area	What is used
Languages	Python 3, JavaScript (ES6), HTML5, CSS3
Python libraries	Standard library only: tkinter (desktop window), argparse, unittest. Nothing to install with pip
Browser features	Web Audio API (beep), Vibration API, Screen Wake Lock API, SVG
External tools	Git, GitHub, PyCharm, GitHub Pages (optional hosting)
Data storage	None. All state is held in memory and resets when the app closes
Setup and Running

You need Git, plus either any web browser (web version) or Python 3.8+ (desktop version).

1. Clone the repository
bash
git clone https://github.com/YOUR-USERNAME/study-timer.git
cd study-timer
2a. Run the web version (fastest, about 30 seconds)

Option 1: open the file directly.

bash
# macOS
open index.html
# Windows
start index.html
# Linux
xdg-open index.html

Option 2: serve it locally, then go to http://localhost:8000 in your browser.

bash
python3 -m http.server 8000
2b. Run the Python desktop version
bash
python3 pomodoro_timer.py

On Windows, use python pomodoro_timer.py. On Linux, if you see No module named tkinter, install it first:

bash
sudo apt install python3-tk
2c. Run the terminal version (works on any machine, no window needed)
bash
python3 cli_timer.py 25

Or run python3 cli_timer.py with no argument and it asks you for the study time. Add --dry-run to only print the plan without waiting.

3. Quick test (under 15 seconds)
Web or desktop: type 0.5 as the study time and press Start. You get 30 seconds of study, a beep, then a 6-second break, then the app returns to ready.
Terminal: python3 cli_timer.py 0.05 gives 3 seconds of study and a 1-second break.
4. Run the automated tests
bash
python3 test_timer.py

Expected result: Ran 9 tests ... OK. The tests cover the break formula, time formatting, input validation, and the terminal version (normal run, bad input, empty input).

Example input and output
You enter (study minutes)	Study countdown	Break countdown	Sessions completed
25	25:00	05:00	1
50	50:00	10:00	1
0.5	00:30	00:06	1
abc or 0	not started	not started	message: "Enter a number between 1 and 600."
Terminal version: example run
text
$ python3 cli_timer.py 25 --dry-run
Study: 25:00
Break: 05:00  (study time / 5)

$ python3 cli_timer.py 0.05
Study: 00:03
Break: 00:01  (study time / 5)
Studying  : 00:03
Studying  : 00:02
Studying  : 00:01
Studying  : 00:00   done
Break time: 00:01
Break time: 00:00   done
Break over. Ready for another round!

$ python3 cli_timer.py abc
Error: 'abc' is not a number. Enter minutes, for example 25.

(The live countdown overwrites the same line, so you only see one timer line at a time.)

Edge cases handled
Situation	What happens
Empty or blank input	Web/desktop: message "Enter a number...", timer does not start. Terminal: asks again
Text such as abc, or 5 min	Rejected with a clear message, no crash
0, negative numbers	Rejected: study time must be greater than 0
Above 600 minutes, inf, nan, 1e9	Rejected
Decimal with a comma (0,5)	Accepted as 0.5
Pause, resume or reset in the middle of a session	Works in both study and break phases
Browser tab in the background	Countdown stays accurate because it uses the system clock
No network	Nothing is downloaded or sent; the app works fully offline
No window available for the desktop version	Prints a message pointing to cli_timer.py instead of crashing
Press Ctrl+C in the terminal version	Stops cleanly with a goodbye message
Screenshots of the web version running

Ready (default 25 minutes), then studying and break time (both captured with 0.5 minutes entered):

Ready	Studying	Break
<img src="docs/screenshot-ready.png" width="220" alt="Timer ready">	<img src="docs/screenshot-studying.png" width="220" alt="Timer studying">	<img src="docs/screenshot-break.png" width="220" alt="Timer on break">
Roadmap
[x] Design the break formula (break = study time / 5)
[x] Build the Python desktop timer with tkinter (pomodoro_timer.py)
[x] Add start, pause, resume and reset controls
[x] Show a live preview of the break length while typing
[x] Build a responsive web version for phones and iPads (index.html, style.css, script.js)
[x] Add a progress ring, light and dark mode, and large touch-friendly buttons
[x] Add a sound and vibration alert when each phase ends
[x] Keep the screen awake while the timer runs (where the browser supports it)
[x] Split the project into separate files and publish it on GitHub with a commit history
[x] Write the README with setup instructions and a system diagram
[x] Move the break formula and input validation into one shared module (timer_logic.py)
[x] Add a terminal version (cli_timer.py) that runs anywhere
[x] Add automated tests (test_timer.py, 9 tests)
[x] Handle edge cases: empty, invalid, huge, inf/nan, missing display
[ ] Host the web version on GitHub Pages
[ ] Save the last used study time and total sessions between visits
[ ] Add a long break after every 4 sessions
[ ] Let the user change the break divisor (for example / 4 or / 6)
[ ] Add a daily study-time statistics page
What Changed Since Ideation
Started as: one Python desktop window (tkinter) with the break formula.
Now: three ways to run the same idea: a web version for phones and iPads, the desktop window, and a terminal version.
Why: a tkinter window cannot run on a phone or iPad, and it fails on machines with no display, so the web and terminal versions make sure the timer can run anywhere.
Shared code: the formula and input checks now live in timer_logic.py so every Python version behaves the same way and can be tested.
Problem statement: unchanged in spirit. The timer still lets you choose the study time and calculates the break for you. It now also covers "works on the devices students actually use".
Demo

Video walkthrough: Watch the demo

Project Structure
study-timer/
├── index.html           # web page structure
├── style.css            # responsive styling (phone, iPad, desktop)
├── script.js            # timer logic and break formula
├── pomodoro_timer.py    # Python desktop version (tkinter window)
├── cli_timer.py         # Python terminal version (no window needed)
├── timer_logic.py       # shared break formula, validation and time formatting
├── test_timer.py        # automated tests
├── docs/                # system diagram and screenshots
├── .gitignore
└── README.md
