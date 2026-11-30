"""
Pomodoro-style Study Timer
--------------------------
Enter your study time (in minutes), press Start, and the timer counts down.
When the study session ends, a break starts automatically.

    break time = study time / 5

Example: 25 min study -> 5 min break, 50 min study -> 10 min break.

Run with:  python pomodoro_timer.py
Requires only the Python standard library (tkinter).
"""

import sys
import time

try:
    import tkinter as tk
    from tkinter import messagebox
except ImportError:
    sys.exit("tkinter is not installed. On Ubuntu/Debian run: sudo apt install python3-tk\n"
             "No window available? Use the terminal version instead: python3 cli_timer.py 25")

from timer_logic import break_seconds, format_time, parse_minutes

# ---------- Colors ----------
BG = "#1e1f2b"
FG = "#f2f2f2"
STUDY_COLOR = "#ff6b6b"
BREAK_COLOR = "#4ecdc4"
TRACK_COLOR = "#33364a"
BTN_BG = "#2d3047"


fmt = format_time   # shared MM:SS formatter from timer_logic.py


class PomodoroApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Study Timer")
        root.configure(bg=BG)
        root.resizable(False, False)

        # State
        self.mode = "idle"          # idle | study | break
        self.running = False
        self.total = 0.0            # total seconds of current phase
        self.remaining = 0.0        # seconds left in current phase
        self.end_time = 0.0         # monotonic time when phase ends
        self.study_seconds = 0.0
        self.sessions_done = 0
        self.tick_job = None

        self._build_ui()
        self._update_break_preview()
        self._draw_ring(1.0, STUDY_COLOR)

    # ---------- UI ----------
    def _build_ui(self):
        tk.Label(self.root, text="Study Timer", font=("Helvetica", 20, "bold"),
                 bg=BG, fg=FG).pack(pady=(18, 4))

        self.mode_label = tk.Label(self.root, text="Ready", font=("Helvetica", 13),
                                   bg=BG, fg=STUDY_COLOR)
        self.mode_label.pack()

        # Ring + time
        self.canvas = tk.Canvas(self.root, width=260, height=260, bg=BG,
                                highlightthickness=0)
        self.canvas.pack(pady=10)
        self.time_text = self.canvas.create_text(130, 130, text="25:00", fill=FG,
                                                 font=("Helvetica", 44, "bold"))

        # Input row
        row = tk.Frame(self.root, bg=BG)
        row.pack(pady=(0, 4))
        tk.Label(row, text="Study time (min):", bg=BG, fg=FG,
                 font=("Helvetica", 12)).pack(side="left", padx=(0, 8))
        self.minutes_var = tk.StringVar(value="25")
        self.minutes_var.trace_add("write", lambda *_: self._on_minutes_change())
        self.spin = tk.Spinbox(row, from_=1, to=600, width=5, textvariable=self.minutes_var,
                               font=("Helvetica", 14), justify="center")
        self.spin.pack(side="left")

        self.break_label = tk.Label(self.root, text="", bg=BG, fg=BREAK_COLOR,
                                    font=("Helvetica", 12))
        self.break_label.pack(pady=(2, 8))

        # Buttons
        btns = tk.Frame(self.root, bg=BG)
        btns.pack(pady=(0, 8))
        self.start_btn = self._button(btns, "Start", self.start)
        self.pause_btn = self._button(btns, "Pause", self.toggle_pause)
        self.reset_btn = self._button(btns, "Reset", self.reset)
        self.start_btn.grid(row=0, column=0, padx=5)
        self.pause_btn.grid(row=0, column=1, padx=5)
        self.reset_btn.grid(row=0, column=2, padx=5)
        self.pause_btn.config(state="disabled")

        self.session_label = tk.Label(self.root, text="Sessions completed: 0",
                                      bg=BG, fg="#9aa0b5", font=("Helvetica", 10))
        self.session_label.pack(pady=(0, 16))

    def _button(self, parent, text, cmd):
        return tk.Button(parent, text=text, command=cmd, width=8,
                         font=("Helvetica", 12, "bold"), bg=BTN_BG, fg=FG,
                         activebackground="#3d4166", activeforeground=FG,
                         relief="flat", bd=0, pady=6, cursor="hand2")

    def _draw_ring(self, fraction: float, color: str):
        """Draw the circular progress ring. fraction = portion of time left (0-1)."""
        self.canvas.delete("ring")
        box = (20, 20, 240, 240)
        self.canvas.create_oval(*box, outline=TRACK_COLOR, width=14, tags="ring")
        extent = 359.99 * max(0.0, min(1.0, fraction))
        if extent > 0:
            self.canvas.create_arc(*box, start=90, extent=extent, style="arc",
                                   outline=color, width=14, tags="ring")
        self.canvas.tag_raise(self.time_text)

    # ---------- Input handling ----------
    def _get_minutes(self):
        """Return minutes, or None if the input is empty/invalid (see timer_logic.py)."""
        try:
            return parse_minutes(self.minutes_var.get())
        except ValueError:
            return None

    def _update_break_preview(self):
        m = self._get_minutes()
        if m is None:
            self.break_label.config(text="Enter a valid number of minutes")
            return
        brk = break_seconds(m * 60)
        self.break_label.config(text=f"Break after session: {fmt(brk)}  (study ÷ 5)")

    def _on_minutes_change(self):
        self._update_break_preview()
        if self.mode == "idle":
            m = self._get_minutes()
            if m:
                self.canvas.itemconfig(self.time_text, text=fmt(m * 60))

    # ---------- Timer control ----------
    def start(self):
        m = self._get_minutes()
        if m is None:
            try:
                parse_minutes(self.minutes_var.get())
            except ValueError as err:
                messagebox.showwarning("Invalid time", str(err))
            return
        self.study_seconds = m * 60
        self._begin_phase("study", self.study_seconds)

    def _begin_phase(self, mode: str, seconds: float):
        self.mode = mode
        self.total = seconds
        self.remaining = seconds
        self.running = True
        self.end_time = time.monotonic() + seconds

        color = STUDY_COLOR if mode == "study" else BREAK_COLOR
        self.mode_label.config(text="Studying 📚" if mode == "study" else "Break time ☕",
                               fg=color)
        self.spin.config(state="disabled")
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="normal", text="Pause")
        self._tick()

    def _tick(self):
        if not self.running:
            return
        self.remaining = self.end_time - time.monotonic()
        color = STUDY_COLOR if self.mode == "study" else BREAK_COLOR

        if self.remaining <= 0:
            self.canvas.itemconfig(self.time_text, text="00:00")
            self._draw_ring(0, color)
            self._phase_finished()
            return

        self.canvas.itemconfig(self.time_text, text=fmt(self.remaining))
        self._draw_ring(self.remaining / self.total, color)
        self.tick_job = self.root.after(200, self._tick)

    def _phase_finished(self):
        self.root.bell()
        if self.mode == "study":
            self.sessions_done += 1
            self.session_label.config(text=f"Sessions completed: {self.sessions_done}")
            break_seconds_left = break_seconds(self.study_seconds)   # <-- break = study / 5
            self._begin_phase("break", break_seconds_left)
        else:
            self.running = False
            self.mode = "idle"
            self.mode_label.config(text="Break over - ready for the next one!", fg=STUDY_COLOR)
            self.spin.config(state="normal")
            self.start_btn.config(state="normal")
            self.pause_btn.config(state="disabled", text="Pause")
            self.canvas.itemconfig(self.time_text, text=fmt(self.study_seconds))
            self._draw_ring(1.0, STUDY_COLOR)

    def toggle_pause(self):
        if self.mode == "idle":
            return
        if self.running:
            self.running = False
            self.remaining = self.end_time - time.monotonic()
            if self.tick_job:
                self.root.after_cancel(self.tick_job)
            self.pause_btn.config(text="Resume")
        else:
            self.running = True
            self.end_time = time.monotonic() + self.remaining
            self.pause_btn.config(text="Pause")
            self._tick()

    def reset(self):
        self.running = False
        if self.tick_job:
            self.root.after_cancel(self.tick_job)
            self.tick_job = None
        self.mode = "idle"
        self.mode_label.config(text="Ready", fg=STUDY_COLOR)
        self.spin.config(state="normal")
        self.start_btn.config(state="normal")
        self.pause_btn.config(state="disabled", text="Pause")
        m = self._get_minutes() or 25
        self.canvas.itemconfig(self.time_text, text=fmt(m * 60))
        self._draw_ring(1.0, STUDY_COLOR)


if __name__ == "__main__":
    try:
        root = tk.Tk()
    except tk.TclError:
        sys.exit("Could not open a window (no display found).\n"
                 "Use the terminal version instead: python3 cli_timer.py 25")
    PomodoroApp(root)
    root.mainloop()
