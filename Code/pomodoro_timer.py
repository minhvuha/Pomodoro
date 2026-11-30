import json
import math
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import wave
from datetime import date

try:
    import tkinter as tk
    from tkinter import ttk
except ImportError:
    tk = ttk = None

from timer_logic import break_seconds, format_time, parse_minutes

fmt = format_time

BG = "#03060c"
PANEL = "#0a1320"
CARD_2 = "#1c324b"
CARD_2_HOVER = "#284669"
TEXT = "#f0f6fc"
MUTED = "#8ba3bd"
AMBER = "#ffaa2b"
AMBER_HOVER = "#ffc059"
SKY = "#5cc2ff"
REST = "#34d3b4"
ERROR = "#ff5d73"
ON_ACCENT = "#171002"
DISABLED_BG = "#152438"
PAPER, INK = "#f4f7fa", "#101e2d"

AIRPORTS = {
    "SIN": ("Singapore", 1.36, 103.99), "KUL": ("Kuala Lumpur", 2.75, 101.71), "BKK": ("Bangkok", 13.69, 100.75),
    "SGN": ("Ho Chi Minh City", 10.82, 106.66), "HAN": ("Hanoi", 21.22, 105.81), "CGK": ("Jakarta", -6.13, 106.66),
    "HKG": ("Hong Kong", 22.31, 113.91), "TPE": ("Taipei", 25.08, 121.23), "HND": ("Tokyo", 35.55, 139.78),
    "ICN": ("Seoul", 37.46, 126.44), "JFK": ("New York", 40.64, -73.78), "BOS": ("Boston", 42.36, -71.01),
    "ORD": ("Chicago", 41.98, -87.90), "MIA": ("Miami", 25.79, -80.29), "YYZ": ("Toronto", 43.68, -79.63),
    "LAX": ("Los Angeles", 33.94, -118.41), "SFO": ("San Francisco", 37.62, -122.38), "LAS": ("Las Vegas", 36.08, -115.15),
    "SEA": ("Seattle", 47.45, -122.31), "DEN": ("Denver", 39.86, -104.67), "ATL": ("Atlanta", 33.64, -84.43),
    "LHR": ("London", 51.47, -0.45), "CDG": ("Paris", 49.01, 2.55), "AMS": ("Amsterdam", 52.31, 4.76),
    "FRA": ("Frankfurt", 50.03, 8.57), "FCO": ("Rome", 41.80, 12.25), "MAD": ("Madrid", 40.47, -3.56),
    "IST": ("Istanbul", 41.28, 28.74), "DXB": ("Dubai", 25.25, 55.37), "DOH": ("Doha", 25.27, 51.61),
    "BOM": ("Mumbai", 19.09, 72.87), "SYD": ("Sydney", -33.94, 151.18), "MEL": ("Melbourne", -37.67, 144.84),
    "AKL": ("Auckland", -37.01, 174.79),
}

ROUTES = [
    ("SIN", "KUL", 60), ("SIN", "CGK", 95), ("SIN", "SGN", 125), ("HAN", "SGN", 125), ("HAN", "BKK", 130),
    ("SIN", "BKK", 150), ("BKK", "HKG", 165), ("HKG", "TPE", 105), ("HND", "ICN", 140), ("HKG", "SIN", 240),
    ("JFK", "BOS", 70), ("JFK", "YYZ", 90), ("LAX", "LAS", 65), ("SFO", "LAX", 85), ("SFO", "SEA", 125),
    ("LAX", "SEA", 170), ("ORD", "DEN", 150), ("JFK", "ORD", 150), ("ATL", "MIA", 120), ("JFK", "MIA", 180),
    ("LHR", "CDG", 75), ("LHR", "AMS", 75), ("FRA", "LHR", 80), ("LHR", "MAD", 140), ("LHR", "FCO", 160),
    ("LHR", "IST", 230), ("DXB", "DOH", 60), ("DXB", "BOM", 200), ("SYD", "MEL", 90), ("SYD", "AKL", 190),
    ("MEL", "AKL", 200),
]

LAND_URL = "https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/land-110m.json"
LAND_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "land-110m.json")

PLANE = [(0, -14), (2.2, -6), (14, 3), (14, 6), (2.2, 3.5), (1.6, 10), (5, 12.5), (5, 14.5), (0, 13.5),
         (-5, 14.5), (-5, 12.5), (-1.6, 10), (-2.2, 3.5), (-14, 6), (-14, 3), (-2.2, -6)]

FALLBACK_LAND = [
    [(-168, 66), (-156, 71), (-141, 70), (-125, 70), (-110, 68), (-95, 68), (-85, 70), (-82, 66), (-90, 64), (-93, 60),
     (-88, 56), (-82, 52), (-79, 55), (-77, 60), (-72, 62), (-65, 60), (-62, 56), (-56, 52), (-60, 47), (-66, 45),
     (-70, 43), (-70, 41.5), (-74, 40), (-76, 37), (-76, 35), (-81, 31), (-80, 26), (-82, 26), (-84, 30), (-89, 30),
     (-94, 29), (-97, 26), (-97, 22), (-95, 19), (-91, 19), (-90, 21), (-87, 21), (-88, 16), (-84, 15), (-83, 10),
     (-79, 9), (-77, 8), (-80, 7), (-84, 9), (-86, 12), (-92, 14), (-96, 16), (-105, 20), (-106, 23), (-110, 23),
     (-112, 24), (-115, 28), (-117, 32), (-120, 34.5), (-124, 40), (-124, 46), (-125, 49), (-130, 54), (-135, 58),
     (-140, 60), (-148, 60), (-152, 58), (-158, 57), (-164, 55), (-160, 59), (-165, 62)],
    [(-77, 8), (-72, 12), (-64, 10.5), (-60, 8), (-52, 5), (-50, 0), (-44, -2), (-35, -5), (-35, -9), (-39, -14),
     (-39, -18), (-41, -22), (-48, -26), (-49, -29), (-53, -34), (-58, -35), (-57, -38), (-62, -39), (-65, -42),
     (-66, -46), (-68, -50), (-69, -52), (-68, -55), (-72, -54), (-75, -50), (-74, -44), (-73, -38), (-71, -30),
     (-70, -20), (-76, -14), (-80, -7), (-81, -4), (-80, 0), (-78, 3)],
    [(-9, 37), (-9, 43), (-2, 43.5), (-1, 46), (-4.5, 48.5), (-1.5, 49.5), (2, 51), (5, 53), (8, 54), (8.5, 57),
     (10.5, 57.5), (10, 54.5), (14, 54), (19, 54.5), (21, 57), (24, 59.5), (30, 60), (23, 60.5), (21, 63), (25, 65.5),
     (22, 65.8), (17, 62), (19, 60), (16.5, 57), (13, 55.5), (11, 59), (8, 58), (5, 59), (5.5, 62), (10, 64),
     (14, 67), (19, 70), (26, 71), (33, 69.5), (41, 67), (34, 66), (38, 64), (44, 66), (54, 68), (60, 69), (68, 69),
     (73, 72.5), (80, 73), (88, 75), (100, 77), (112, 74), (130, 72), (140, 72), (150, 71), (160, 69.5), (170, 70),
     (178, 69), (178, 65), (170, 60), (163, 60), (160, 54), (156, 51), (156, 57), (152, 59), (143, 59), (137, 54),
     (141, 52), (140, 48), (135, 43), (131, 42.5), (129, 40), (127, 39), (129, 35), (126, 34.5), (126, 37.5),
     (125, 39.5), (121, 39), (122, 37), (119, 35), (121.5, 31), (122, 29), (119, 25), (115, 22.5), (110, 21),
     (108, 21.5), (106, 19), (109, 15), (109, 12), (105, 9), (103, 10.5), (100, 13.5), (99, 10), (100, 7), (103, 2),
     (104, 1.3), (101, 3), (98.5, 8), (98, 12), (97, 16.5), (94, 16), (94, 19), (92, 22), (90, 22), (87, 21.5),
     (85, 19.5), (80, 15), (80, 10), (77.5, 8), (75, 12), (73, 17), (72.5, 21), (70, 21), (67, 24.5), (62, 25),
     (57, 25.5), (56.5, 27), (52, 28), (50, 30), (48, 29.5), (50, 26), (51.5, 24), (54, 24), (56.5, 26), (58, 23.5),
     (59.5, 22.5), (57, 19), (52, 16), (45, 13), (43, 13), (39, 21), (35, 28), (34.5, 29.5), (32.5, 30), (34.5, 31.5),
     (35.5, 34), (36, 36.5), (32, 36.5), (28, 36.5), (26, 38.5), (26.5, 40), (24, 38), (22.5, 36.5), (21, 38),
     (19.5, 40), (18.5, 42), (13.5, 45.5), (12.5, 44), (16, 41.5), (18.5, 40), (16, 38), (15.5, 38), (12, 41.5),
     (10, 44), (8, 44), (4, 43.3), (3, 42), (0, 39), (-1, 37.5), (-5, 36.2)],
    [(-17, 21), (-16, 28), (-10, 30), (-6, 35.8), (-2, 35), (10, 37), (11, 33), (20, 32), (25, 32), (32, 31),
     (34, 28), (37, 22), (39, 16), (43, 12), (51, 12), (51, 10), (48, 5), (41, -2), (39, -6), (40, -11), (40, -15),
     (35, -20), (35, -24), (32, -28), (28, -33), (20, -35), (18, -32), (15, -27), (12, -18), (13, -12), (12, -5),
     (9, -1), (9.5, 4), (6, 4.5), (2, 6), (-4, 5), (-8, 4.5), (-12, 7.5), (-15, 11), (-17, 14.5), (-16.5, 19)],
    [(114, -22), (122, -18), (127, -14), (130, -12), (136, -12), (137, -16), (141, -17), (142, -11), (146, -19),
     (150, -23), (153, -28), (151, -34), (150, -37), (145, -38.5), (140, -38), (138, -35), (135, -34.5),
     (131, -31.5), (124, -33.5), (118, -35), (115, -34), (115, -30), (113, -26)],
    [(-73, 78), (-60, 82), (-30, 83), (-20, 80), (-18, 75), (-22, 70), (-32, 68), (-42, 60), (-48, 61), (-53, 66),
     (-55, 70), (-60, 76)],
    [(-5, 50), (1.5, 51), (1.5, 53), (-2, 56), (-2, 58.5), (-5, 58.5), (-6, 56), (-3, 54.8), (-5, 52)],
    [(-10, 52), (-6, 52), (-6, 55), (-8.5, 55)],
    [(-24, 65.5), (-18, 66.5), (-14, 65), (-18, 63.5), (-22.5, 64)],
    [(130, 31), (132, 33.5), (135, 34), (140, 35), (141, 38), (142, 40), (140, 41.5), (139.5, 38), (136.5, 37),
     (132, 35.5), (130, 33)],
    [(140, 42), (145, 43.5), (144, 45), (141.5, 45)],
    [(95, 5.5), (98, 4), (104, -1), (106, -3.5), (104, -5.5), (100, -2)],
    [(105.5, -6.5), (114.5, -7.5), (114, -8.5), (106, -7)],
    [(109, 2), (111, 1.5), (116, 7), (119, 5), (118, 1), (116, -3.5), (110, -3)],
    [(131, -1), (140, -2.5), (147, -6), (150, -10), (144, -8), (138, -8), (132, -4)],
    [(120, 18.5), (122, 18), (124, 12.5), (126, 7), (125, 6), (122, 8), (121, 13)],
    [(172.7, -34.5), (175, -37), (178, -37.7), (176, -41.5), (174.5, -39)],
    [(172.5, -40.5), (174.5, -41.5), (171, -44.5), (169, -46.5), (166.5, -46)],
    [(49, -12), (50.5, -15.5), (47, -25), (44, -24), (43.5, -20), (46, -15.5)],
    [(-85, 22), (-82, 23), (-77, 21.5), (-74, 20), (-78, 20)],
    [(120, 23), (121.5, 25), (122, 24.5), (120.8, 22)],
    [(lo, -72) for lo in range(-180, 181, 10)] + [(180, -90), (-180, -90)],
]


def fmt_minutes(m):
    if m < 1:
        return f"{round(m * 60)} s"
    if m < 60:
        return f"{round(m, 1):g} min"
    h, r = divmod(int(round(m)), 60)
    return f"{h} h" + (f" {r} min" if r else "")


def prep(lon, lat):
    lam, phi = math.radians(lon), math.radians(lat)
    return (math.sin(lam), math.cos(lam), math.sin(phi), math.cos(phi))


def vec3(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))


def dot3(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def angle_between(a, b):
    l1, p1, l2, p2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2
    return 2 * math.asin(min(1, math.sqrt(h)))


def interp(a, b, t):
    va, vb, om = vec3(*a), vec3(*b), angle_between(a, b)
    if om < 1e-9:
        return a
    s = math.sin(om)
    ka, kb = math.sin((1 - t) * om) / s, math.sin(t * om) / s
    x, y, z = (ka * va[i] + kb * vb[i] for i in range(3))
    return (math.degrees(math.atan2(y, x)), math.degrees(math.atan2(z, math.hypot(x, y))))


def est_minutes(km):
    return max(10, round(20 + km / 13.3))


_REAL_ROUTES = {frozenset((a, b)): m for a, b, m in ROUTES}


def route_minutes(a, b):
    key = frozenset((a, b))
    if key in _REAL_ROUTES:
        return _REAL_ROUTES[key], True
    pa, pb = (AIRPORTS[a][2], AIRPORTS[a][1]), (AIRPORTS[b][2], AIRPORTS[b][1])
    return est_minutes(angle_between(pa, pb) * 6371), False


def pick_routes(study_minutes):
    candidates = []
    for f, t, mn in ROUTES:
        candidates.append((f, t, mn, True))
        candidates.append((t, f, mn, True))
    codes = sorted(AIRPORTS)
    for i, f in enumerate(codes):
        for t in codes[i + 1:]:
            if frozenset((f, t)) not in _REAL_ROUTES:
                mn, _ = route_minutes(f, t)
                candidates.append((f, t, mn, False))
                candidates.append((t, f, mn, False))
    candidates.sort(key=lambda item: abs(item[2] - study_minutes) + (0 if item[3] else 2))
    return [(f, t, mn) for f, t, mn, _ in candidates]


def sun_position(t=None):
    t = time.time() if t is None else t
    d = t / 86400.0 + 2440587.5 - 2451545.0
    mean_long = math.radians((280.460 + 0.9856474 * d) % 360)
    mean_anom = math.radians((357.528 + 0.9856003 * d) % 360)
    ecl_long = mean_long + math.radians(1.915) * math.sin(mean_anom) + math.radians(0.020) * math.sin(2 * mean_anom)
    obliq = math.radians(23.439 - 0.0000004 * d)
    decl = math.asin(math.sin(obliq) * math.sin(ecl_long))
    ra = math.atan2(math.cos(obliq) * math.sin(ecl_long), math.cos(ecl_long))
    gmst = math.radians((280.46061837 + 360.98564736629 * d) % 360)
    lon = (math.degrees(ra - gmst) + 540) % 360 - 180
    return lon, math.degrees(decl)


def _mix_hex(c1, c2, t):
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    r = round(r1 + (r2 - r1) * t)
    g = round(g1 + (g2 - g1) * t)
    b = round(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def satellite_sea_color(sun_dot):
    day_factor = max(0.0, min(1.0, (sun_dot + 0.14) / 0.34))
    return _mix_hex("#040b18", "#103b63", day_factor)


def satellite_land_colors(lon, lat, sun_dot):
    abs_lat = abs(lat)
    if abs_lat > 67:
        base_day, coast_day = "#dce6ef", "#eef5fa"
    elif 15 <= abs_lat <= 33 and (-20 <= lon <= 62 or -122 <= lon <= -98 or 115 <= lon <= 145):
        base_day, coast_day = "#b89558", "#d4b47a"
    elif abs_lat > 48:
        base_day, coast_day = "#3b5e4c", "#6c917d"
    else:
        base_day, coast_day = "#2d6a45", "#5c9972"

    night_fill = "#0c1824"
    night_coast = "#233d54"
    day_factor = max(0.0, min(1.0, (sun_dot + 0.14) / 0.34))
    fill = _mix_hex(night_fill, base_day, day_factor)
    coast = _mix_hex(night_coast, coast_day, day_factor)

    if sun_dot < -0.08 and abs_lat < 58:
        night_strength = max(0.0, min(1.0, (-sun_dot - 0.08) / 0.45))
        fill = _mix_hex(fill, "#332612", 0.32 * night_strength)
        coast = _mix_hex(coast, "#8f6929", 0.45 * night_strength)

    return fill, coast


def decode_land(topo):
    sc, tr = topo["transform"]["scale"], topo["transform"]["translate"]
    arcs = []
    for a in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in a:
            x += dx
            y += dy
            pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(pts)

    def ring(idxs):
        out = []
        for i in idxs:
            pts = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.extend(pts if not out else pts[1:])
        return out

    rings = []

    def walk(g):
        t = g["type"]
        if t == "GeometryCollection":
            for x in g["geometries"]:
                walk(x)
        elif t == "Polygon":
            rings.append(ring(g["arcs"][0]))
        elif t == "MultiPolygon":
            for poly in g["arcs"]:
                rings.append(ring(poly[0]))

    for o in topo["objects"].values():
        walk(o)
    return rings


def flight_profile(p):
    e = lambda x: x * x * (3 - 2 * x)
    return min(e(min(1, p / 0.18)), e(min(1, (1 - p) / 0.18)))


def flight_stage(p):
    return ("Cleared for takeoff. Wheels up." if p < 0.03 else "Climbing out. Phones in flight mode." if p < 0.2
            else "Cruising altitude. Settle in and focus." if p < 0.85
            else "Starting descent. Finish the page you are on." if p < 0.97 else "On final approach.")


SAMPLE_RATE = 44100


def _tone(freq, seconds, volume=0.6):
    n = int(SAMPLE_RATE * seconds)
    fade = max(1, int(SAMPLE_RATE * 0.01))
    samples = []
    for i in range(n):
        envelope = min(1.0, i / fade, (n - i) / fade)
        samples.append(int(32767 * volume * envelope * math.sin(2 * math.pi * freq * i / SAMPLE_RATE)))
    return samples


def _silence(seconds):
    return [0] * int(SAMPLE_RATE * seconds)


def write_wav(path, samples):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(b"".join(struct.pack("<h", s) for s in samples))


def make_alarm_files():
    folder = os.path.join(tempfile.gettempdir(), "study_timer_sounds")
    os.makedirs(folder, exist_ok=True)
    beeps = []
    for _ in range(2):
        for _ in range(3):
            beeps += _tone(880, 0.22) + _silence(0.14)
        beeps += _silence(0.35)
    chime = []
    for freq in (523.25, 659.25, 783.99, 1046.5):
        chime += _tone(freq, 0.28, volume=0.5) + _silence(0.05)
    paths = {"study": os.path.join(folder, "study_done.wav"),
             "break": os.path.join(folder, "break_done.wav")}
    write_wav(paths["study"], beeps)
    write_wav(paths["break"], chime)
    return paths


def play_sound(path):
    quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    try:
        if sys.platform == "darwin":
            subprocess.Popen(["afplay", path], **quiet)
            return True
        if sys.platform.startswith("win"):
            import winsound
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            return True
        for player in ("paplay", "aplay", "play"):
            exe = shutil.which(player)
            if exe:
                subprocess.Popen([exe, path], **quiet)
                return True
    except Exception:
        pass
    return False


def speak_text(text):
    quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    safe = text.replace('"', "").replace("'", "")
    try:
        if sys.platform == "darwin" and shutil.which("say"):
            subprocess.Popen(["say", safe], **quiet)
            return True
        if sys.platform.startswith("win"):
            ps = (
                "Add-Type -AssemblyName System.Speech; "
                "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                f"$s.Speak('{safe}');"
            )
            subprocess.Popen(["powershell", "-NoProfile", "-Command", ps], **quiet)
            return True
        for cmd in ("espeak", "spd-say"):
            exe = shutil.which(cmd)
            if exe:
                subprocess.Popen([exe, safe], **quiet)
                return True
    except Exception:
        pass
    return False


def round_rect(canvas, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


class RoundButton(tk.Canvas if tk else object):
    def __init__(self, parent, text, command, width=120, height=44, radius=14,
                 bg=CARD_2, hover=CARD_2_HOVER, fg=TEXT, font=None, parent_bg=PANEL):
        super().__init__(parent, width=width, height=height, bg=parent_bg,
                         highlightthickness=0, bd=0, cursor="hand2")
        self._command = command
        self._bg, self._hover, self._fg = bg, hover, fg
        self._enabled = True
        self._shape = round_rect(self, 1, 1, width - 1, height - 1, radius, fill=bg, outline="")
        self._label = self.create_text(width / 2, height / 2, text=text, fill=fg, font=font)
        self.bind("<Button-1>", self._click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", lambda e: self._redraw())

    def _click(self, _event=None):
        if self._enabled:
            self._command()

    def _on_enter(self, _event=None):
        if self._enabled:
            self.itemconfig(self._shape, fill=self._hover)

    def _redraw(self):
        self.itemconfig(self._shape, fill=self._bg if self._enabled else DISABLED_BG)
        self.itemconfig(self._label, fill=self._fg if self._enabled else MUTED)
        self.config(cursor="hand2" if self._enabled else "arrow")

    def set_text(self, text):
        self.itemconfig(self._label, text=text)

    def set_colors(self, bg, hover, fg):
        self._bg, self._hover, self._fg = bg, hover, fg
        self._redraw()

    def set_enabled(self, enabled):
        self._enabled = enabled
        self._redraw()


BTN_W = 326
FONT = "Helvetica"


class PomodoroApp:
    def __init__(self, root):
        self.root = root
        root.title("Study Flight")
        root.configure(bg=BG)
        root.geometry("1120x740")
        root.minsize(900, 620)

        self.phase = "idle"
        self.mins = 60.0
        self.route_mode = "auto"
        self.custom_from = "JFK"
        self.custom_to = "LAX"
        self.time_offset_h = 0
        self.alt = 0
        self.route = None
        self.running = False
        self.p = 0.0
        self.total = self.remaining = self.end_time = 0.0
        self.sessions_done = 0
        self.sound_on = True
        self.voice_on = True
        self.view = "follow"
        self.lay_end = self.lay_total = 0.0
        self.lay_on = False
        self.ticket = {}
        self.abort_time = 0.0
        self.land = self._pack_rings(FALLBACK_LAND)
        self.land_msg = None
        self.cam = None
        self.last = time.time()
        self._sync = False
        self.grat = self._graticule()

        try:
            self.sounds = make_alarm_files()
        except OSError:
            self.sounds = {}

        self.side = tk.Frame(root, bg=PANEL, width=380)
        self.side.pack(side="left", fill="y")
        self.side.pack_propagate(False)
        self.cv = tk.Canvas(root, bg=BG, highlightthickness=0)
        self.cv.pack(side="left", fill="both", expand=True)

        self.frames = {}
        self._build_idle()
        self._build_ticket()
        self._build_fly()
        self._build_arr()
        self._bind_keys()
        self._on_minutes_change()
        self.show("idle")
        threading.Thread(target=self._load_land, daemon=True).start()
        self.root.after(100, self._frame)
        self.root.after(250, self._tick)

    @staticmethod
    def _pack_rings(rings):
        return [([(lo, la) for lo, la in rg], [prep(lo, la) for lo, la in rg]) for rg in rings]

    def _label(self, parent, text="", size=12, bold=False, color=TEXT, **kw):
        return tk.Label(parent, text=text, bg=PANEL, fg=color, font=(FONT, size, "bold" if bold else "normal"),
                        anchor="w", justify="left", **kw)

    def _button(self, parent, text, cmd, primary=False, small=False, width=BTN_W):
        return RoundButton(parent, text, cmd, width=width, height=34 if small else 46, radius=11 if small else 15,
                           bg=AMBER if primary else CARD_2, hover=AMBER_HOVER if primary else CARD_2_HOVER,
                           fg=ON_ACCENT if primary else TEXT, font=(FONT, 11 if small else 13, "bold"))

    def _build_idle(self):
        f = tk.Frame(self.side, bg=PANEL, padx=20, pady=12)
        self.frames["idle"] = f
        self._label(f, "Study Flight", 21, True, AMBER).pack(fill="x")
        self._label(f, "break time = study time \u00f7 5", 10, color=MUTED).pack(fill="x")

        self._label(f, "Study duration (0.01\u2013600 min)", 13, True).pack(fill="x", pady=(8, 0))
        self.mins_out = self._label(f, "60 min", 26, True)
        self.mins_out.pack(fill="x")
        self.scale = tk.Scale(f, from_=1, to=240, orient="horizontal", showvalue=0, bg=PANEL, fg=TEXT,
                              troughcolor=CARD_2, highlightthickness=0, bd=0, command=self._on_slide)
        self.scale.set(60)
        self.scale.pack(fill="x", pady=1)

        row = tk.Frame(f, bg=PANEL)
        row.pack(fill="x", pady=(2, 4))
        self.chips = {}
        for m, t in ((1, "1m"), (15, "15m"), (25, "25m"), (45, "45m"), (60, "60m"), (120, "2h"), (180, "3h")):
            b = self._button(row, t, lambda m=m: self.set_minutes(m), small=True, width=44)
            b.pack(side="left", padx=1)
            self.chips[m] = b

        erow = tk.Frame(f, bg=PANEL)
        erow.pack(fill="x", pady=(2, 0))
        self._label(erow, "Exact minutes:", 10, color=MUTED).pack(side="left")
        self.minutes_var = tk.StringVar(value="60")
        self.minutes_var.trace_add("write", lambda *_: self._on_minutes_change())
        self.entry = tk.Entry(erow, textvariable=self.minutes_var, width=7, justify="center", font=(FONT, 14, "bold"),
                              bg=CARD_2, fg=TEXT, insertbackground=TEXT, relief="flat",
                              highlightthickness=2, highlightbackground=CARD_2, highlightcolor=SKY)
        self.entry.pack(side="left", padx=8, ipady=2)
        self.msg_idle = self._label(f, "", 10, color=REST, wraplength=335)
        self.msg_idle.pack(fill="x", pady=(2, 4))

        mrow = tk.Frame(f, bg=PANEL)
        mrow.pack(fill="x", pady=(2, 2))
        self.mode_auto_b = self._button(mrow, "Mode: Closest match", lambda: self.set_route_mode("auto"),
                                        small=True, width=165)
        self.mode_auto_b.pack(side="left", padx=(0, 4))
        self.mode_cust_b = self._button(mrow, "Mode: Pick airports", lambda: self.set_route_mode("custom"),
                                        small=True, width=165)
        self.mode_cust_b.pack(side="left")

        self.custom_row = tk.Frame(f, bg=PANEL)
        codes = sorted(AIRPORTS)
        self._label(self.custom_row, "From:", 10, color=MUTED).pack(side="left")
        self.from_var = tk.StringVar(value=self.custom_from)
        self.from_cb = ttk.Combobox(self.custom_row, textvariable=self.from_var, values=codes, width=6, state="readonly")
        self.from_cb.pack(side="left", padx=(4, 10))
        self.from_cb.bind("<<ComboboxSelected>>", lambda e: self._on_custom_airport())

        self._label(self.custom_row, "To:", 10, color=MUTED).pack(side="left")
        self.to_var = tk.StringVar(value=self.custom_to)
        self.to_cb = ttk.Combobox(self.custom_row, textvariable=self.to_var, values=codes, width=6, state="readonly")
        self.to_cb.pack(side="left", padx=(4, 10))
        self.to_cb.bind("<<ComboboxSelected>>", lambda e: self._on_custom_airport())

        self.swap_b = self._button(self.custom_row, "Swap", self.swap_airports, small=True, width=62)
        self.swap_b.pack(side="left")

        rt = tk.Frame(f, bg=PANEL)
        rt.pack(fill="x", pady=2)
        self.iF = self._label(rt, "", 26, True)
        self.iF.grid(row=0, column=0, sticky="w")
        self._label(rt, "to", 11, color=MUTED).grid(row=0, column=1, padx=12)
        self.iT = self._label(rt, "", 26, True)
        self.iT.grid(row=0, column=2, sticky="w")
        self.iFc = self._label(rt, "", 10, color=MUTED)
        self.iFc.grid(row=1, column=0, sticky="w")
        self.iTc = self._label(rt, "", 10, color=MUTED)
        self.iTc.grid(row=1, column=2, sticky="w")
        self.iInfo = self._label(f, "", 10, color=MUTED, wraplength=335)
        self.iInfo.pack(fill="x", pady=(1, 4))

        trow = tk.Frame(f, bg=PANEL)
        trow.pack(fill="x", pady=(2, 4))
        self._label(trow, "Sun clock:", 10, color=MUTED).pack(side="left")
        self._button(trow, "-2h", lambda: self.shift_sun(-2), small=True, width=42).pack(side="left", padx=2)
        self._button(trow, "+2h", lambda: self.shift_sun(2), small=True, width=42).pack(side="left", padx=2)
        self._button(trow, "Now", lambda: self.shift_sun(0, reset=True), small=True, width=48).pack(side="left", padx=2)
        self.sun_lbl = self._label(trow, "Live PC", 10, color=SKY)
        self.sun_lbl.pack(side="left", padx=6)

        self._label(f, "Passenger name (optional)", 10, color=MUTED).pack(fill="x")
        self.pax = tk.Entry(f, bg=CARD_2, fg=TEXT, insertbackground=TEXT, relief="flat", font=(FONT, 12))
        self.pax.pack(fill="x", ipady=4, pady=(1, 6))

        self.reroll_b = self._button(f, "Another route", self.reroll)
        self.reroll_b.pack(pady=2)
        self._button(f, "Print boarding pass", self.print_ticket, primary=True).pack(pady=2)

        srow = tk.Frame(f, bg=PANEL)
        srow.pack(pady=(4, 0))
        self.sound_btn = self._button(srow, "Beep: ON", self.toggle_sound, small=True, width=106)
        self.sound_btn.pack(side="left", padx=2)
        self.voice_btn = self._button(srow, "Voice: ON", self.toggle_voice, small=True, width=106)
        self.voice_btn.pack(side="left", padx=2)
        self.test_btn = self._button(srow, "Test alert", self.test_sound, small=True, width=106)
        self.test_btn.pack(side="left", padx=2)
        self.note = self._label(f, "", 10, color=AMBER, wraplength=335)
        self.note.pack(fill="x", pady=(4, 0))

    def _build_ticket(self):
        f = tk.Frame(self.side, bg=PANEL, padx=18, pady=18)
        self.frames["ticket"] = f
        self._label(f, "Your boarding pass", 16, True).pack(fill="x", pady=(0, 8))
        self.tkv = tk.Canvas(f, width=330, height=340, bg=PANEL, highlightthickness=0)
        self.tkv.pack()
        self._button(f, "Board and take off", self.board, primary=True).pack(pady=(12, 3))
        self._button(f, "Change flight", lambda: self.show("idle")).pack(pady=3)

    def _build_fly(self):
        f = tk.Frame(self.side, bg=PANEL, padx=22, pady=18)
        self.frames["fly"] = f
        self.fN = self._label(f, "", 18, True, AMBER)
        self.fN.pack(fill="x")
        self.fR = self._label(f, "", 11, color=MUTED, wraplength=330)
        self.fR.pack(fill="x", pady=(0, 12))
        self._label(f, "Time to landing", 11, color=MUTED).pack(fill="x")
        self.rem_l = self._label(f, "00:00", 44, True)
        self.rem_l.pack(fill="x")
        self.pb = tk.Canvas(f, height=8, bg=CARD_2, highlightthickness=0)
        self.pb.pack(fill="x", pady=10)
        grid = tk.Frame(f, bg=PANEL)
        grid.pack(fill="x")
        self.stat = {}
        for i, (k, t) in enumerate((("alt", "Altitude (km)"), ("spd", "Speed (km/h)"), ("dst", "Flown (km)"))):
            self.stat[k] = self._label(grid, "0", 20, True)
            self.stat[k].grid(row=0, column=i, sticky="w", padx=(0, 18))
            self._label(grid, t, 9, color=MUTED).grid(row=1, column=i, sticky="w")
        self.msg = self._label(f, "", 12, wraplength=330)
        self.msg.pack(fill="x", pady=14)
        self.pause_b = self._button(f, "Pause (turbulence)", self.toggle_pause)
        self.pause_b.pack(pady=3)
        self.view_b = self._button(f, "View: follow", self.toggle_view)
        self.view_b.pack(pady=3)
        self.abort_b = self._button(f, "Abort flight", self.abort)
        self.abort_b.pack(pady=3)

    def _build_arr(self):
        f = tk.Frame(self.side, bg=PANEL, padx=22, pady=18)
        self.frames["arr"] = f
        self.aT = self._label(f, "Landed", 22, True, AMBER, wraplength=330)
        self.aT.pack(fill="x")
        self.aS = self._label(f, "", 12, color=MUTED, wraplength=330)
        self.aS.pack(fill="x", pady=(6, 14))
        self._label(f, "Layover (break = study time \u00f7 5)", 11, color=MUTED).pack(fill="x")
        self.lay_l = self._label(f, "00:00", 44, True)
        self.lay_l.pack(fill="x")
        self.lb = tk.Canvas(f, height=8, bg=CARD_2, highlightthickness=0)
        self.lb.pack(fill="x", pady=10)
        self.aM = self._label(f, "", 12, wraplength=330)
        self.aM.pack(fill="x", pady=8)
        self._button(f, "Skip layover", self.skip_layover).pack(pady=3)
        self._button(f, "Book next flight", lambda: self.show("idle"), primary=True).pack(pady=3)
        self.dots = tk.Canvas(f, width=170, height=14, bg=PANEL, highlightthickness=0)
        self.dots.pack(pady=(16, 0))

    def _bind_keys(self):
        self.root.bind("<space>", lambda e: self.toggle_pause() if self.phase == "fly" else None)
        self.root.bind("<Escape>", lambda e: self._escape())
        self.entry.bind("<Return>", lambda e: self.print_ticket())

    def _escape(self):
        if self.phase == "fly":
            self.abort()
        elif self.phase in ("ticket", "arr"):
            self.show("idle")

    def show(self, phase):
        self.phase = phase
        for fr in self.frames.values():
            fr.pack_forget()
        self.frames[phase].pack(fill="both", expand=True)
        if phase in ("idle", "ticket"):
            self.root.title("Study Flight")
        if phase == "arr":
            self._update_sessions()

    def _update_sessions(self):
        self.dots.delete("all")
        for i in range(8):
            x = 10 + i * 20
            if i < self.sessions_done:
                self.dots.create_oval(x - 5, 2, x + 5, 12, fill=REST, outline="")
            else:
                self.dots.create_oval(x - 5, 2, x + 5, 12, fill="", outline=CARD_2, width=2)

    def _on_slide(self, v):
        if self._sync:
            return
        self._sync = True
        self.minutes_var.set(str(int(float(v))))
        self._sync = False

    def set_minutes(self, minutes):
        self.minutes_var.set(str(minutes))

    def _on_minutes_change(self):
        try:
            m = parse_minutes(self.minutes_var.get())
        except ValueError as err:
            self.msg_idle.config(fg=ERROR, text=str(err))
            self.entry.config(highlightbackground=ERROR, highlightcolor=ERROR)
            return
        self.entry.config(highlightbackground=CARD_2, highlightcolor=SKY)
        self.mins, self.alt = m, 0
        if not self._sync:
            self._sync = True
            self.scale.set(min(240, max(1, round(m))))
            self._sync = False
        self.pick_route()

    def set_route_mode(self, mode):
        self.route_mode = mode
        if mode == "custom":
            self.custom_row.pack(fill="x", pady=(2, 4))
            self.reroll_b.set_enabled(False)
        else:
            self.custom_row.pack_forget()
            self.reroll_b.set_enabled(True)
        auto_on = mode == "auto"
        self.mode_auto_b.set_colors(SKY if auto_on else CARD_2, SKY if auto_on else CARD_2_HOVER,
                                    "#06202f" if auto_on else TEXT)
        self.mode_cust_b.set_colors(SKY if not auto_on else CARD_2, SKY if not auto_on else CARD_2_HOVER,
                                    "#06202f" if not auto_on else TEXT)
        self.pick_route()

    def _on_custom_airport(self):
        f, t = self.from_var.get(), self.to_var.get()
        if f == t:
            codes = sorted(AIRPORTS)
            t = codes[(codes.index(f) + 1) % len(codes)]
            self.to_var.set(t)
        self.custom_from, self.custom_to = f, t
        self.pick_route()

    def swap_airports(self):
        self.custom_from, self.custom_to = self.custom_to, self.custom_from
        self.from_var.set(self.custom_from)
        self.to_var.set(self.custom_to)
        self.pick_route()

    def shift_sun(self, delta_h, reset=False):
        self.time_offset_h = 0 if reset else max(-24, min(24, self.time_offset_h + delta_h))
        self.sun_lbl.config(text="Live PC" if self.time_offset_h == 0 else f"{self.time_offset_h:+d}h")

    def reroll(self):
        if self.route_mode == "auto":
            self.alt += 1
            self.pick_route()

    def pick_route(self):
        if self.route_mode == "custom":
            f, t = self.custom_from, self.custom_to
            mn, is_real = route_minutes(f, t)
        else:
            ranked = pick_routes(self.mins)
            n = min(6, len(ranked))
            f, t, mn = ranked[self.alt % n]
            is_real = frozenset((f, t)) in _REAL_ROUTES
        a, b = (AIRPORTS[f][2], AIRPORTS[f][1]), (AIRPORTS[t][2], AIRPORTS[t][1])
        ang = angle_between(a, b)
        self.route = {"f": f, "t": t, "min": mn, "is_real": is_real, "a": a, "b": b,
                      "ang": ang, "km": round(ang * 6371), "pa": prep(*a), "pb": prep(*b)}
        r = self.route
        self.iF.config(text=f)
        self.iT.config(text=t)
        self.iFc.config(text=AIRPORTS[f][0])
        self.iTc.config(text=AIRPORTS[t][0])
        kind_txt = "Scheduled" if is_real else "Est."
        self.iInfo.config(
            text=f"Your session: {fmt_minutes(self.mins)} \u2022 {kind_txt} flight {fmt_minutes(mn)} ({r['km']:,} km)"
        )
        self.mins_out.config(text=fmt_minutes(self.mins))
        self.msg_idle.config(fg=REST, text=f"Layover afterwards: {fmt(break_seconds(self.mins * 60))}  (study \u00f7 5)")
        for m, b in self.chips.items():
            on = abs(m - self.mins) < 1e-9
            b.set_colors(SKY if on else CARD_2, SKY if on else CARD_2_HOVER, "#06202f" if on else TEXT)

    def play_alarm(self, kind, spoken_text=None):
        self.root.lift()
        if self.sound_on:
            path = self.sounds.get(kind)
            if not (path and play_sound(path)):
                self.root.bell()
        if self.voice_on and spoken_text:
            delay_ms = 900 if self.sound_on else 0
            self.root.after(delay_ms, lambda txt=spoken_text: speak_text(txt))

    def toggle_sound(self):
        self.sound_on = not self.sound_on
        self.sound_btn.set_text("Beep: ON" if self.sound_on else "Beep: OFF")

    def toggle_voice(self):
        self.voice_on = not self.voice_on
        self.voice_btn.set_text("Voice: ON" if self.voice_on else "Voice: OFF")

    def test_sound(self):
        self.play_alarm("study", "Beep. Flight alert test.")

    def print_ticket(self):
        try:
            parse_minutes(self.minutes_var.get())
        except ValueError:
            self.root.bell()
            self.entry.focus_set()
            return
        r = self.route
        name = self.pax.get().strip() or "Student"
        info = {"no": "SA%d" % random.randint(100, 999), "seat": "%d%s" % (random.randint(1, 30), random.choice("ABCDEF")),
                "gate": "%s%d" % (random.choice("ABCD"), random.randint(1, 30))}
        self.ticket = info
        c = self.tkv
        c.delete("all")
        c.create_rectangle(0, 0, 330, 340, fill=PAPER, outline="")
        c.create_text(14, 18, text="STUDY AIR", anchor="w", fill="#2b6ea3", font=(FONT, 12, "bold"))
        c.create_text(316, 18, text="FOCUS CLASS", anchor="e", fill="#2b6ea3", font=(FONT, 12, "bold"))
        c.create_line(14, 32, 316, 32, fill=AMBER, width=2)
        c.create_text(14, 64, text=r["f"], anchor="w", fill=INK, font=(FONT, 30, "bold"))
        c.create_text(316, 64, text=r["t"], anchor="e", fill=INK, font=(FONT, 30, "bold"))
        c.create_text(14, 92, text=AIRPORTS[r["f"]][0], anchor="w", fill="#52667a", font=(FONT, 10))
        c.create_text(316, 92, text=AIRPORTS[r["t"]][0], anchor="e", fill="#52667a", font=(FONT, 10))
        c.create_polygon([(165 + x * 0.9, 64 + y * 0.9) for x, y in PLANE], fill="#2b6ea3", outline="")
        fields = [("Passenger", name.upper()[:12]), ("Flight", info["no"]), ("Date", date.today().strftime("%d %b").upper()),
                  ("Gate", info["gate"]), ("Seat", info["seat"]), ("Study time", fmt_minutes(self.mins).upper()),
                  ("Distance", f"{r['km']:,} KM"), ("Layover", fmt_minutes(self.mins / 5).upper()),
                  ("Status", "CONFIRMED")]
        for i, (k, v) in enumerate(fields):
            x, y = 14 + (i % 3) * 104, 122 + (i // 3) * 54
            c.create_text(x, y, text=k, anchor="w", fill="#52667a", font=(FONT, 9))
            c.create_text(x, y + 18, text=v, anchor="w", fill=INK, font=(FONT, 13, "bold"))
        rnd = random.Random(info["no"])
        x = 14
        while x < 310:
            w = rnd.choice((2, 2, 3, 5))
            c.create_rectangle(x, 288, x + w, 330, fill=INK, outline="")
            x += w + rnd.choice((2, 3, 4))
        c.create_text(316, 278, text=f"{info['no']}  {info['seat']}", anchor="e", fill=INK, font=(FONT, 10, "bold"))
        c.move("all", 0, -340)
        self.show("ticket")
        self._slide(0)

    def _slide(self, step):
        if step < 20:
            self.tkv.move("all", 0, 17)
            self.root.after(30, lambda: self._slide(step + 1))

    def board(self):
        r = self.route
        self.total = self.mins * 60.0
        self.remaining, self.end_time = self.total, time.monotonic() + self.total
        self.running, self.lay_on = True, False
        self.fN.config(text=f"{self.ticket['no']}   {r['f']} to {r['t']}")
        self.fR.config(text=f"{AIRPORTS[r['f']][0]} to {AIRPORTS[r['t']][0]}, "
                            f"seat {self.ticket['seat']}, gate {self.ticket['gate']}")
        self.pause_b.set_text("Pause (turbulence)")
        self.show("fly")
        self._update_hud()

    def toggle_pause(self):
        if self.phase != "fly":
            return
        if self.running:
            self.remaining, self.running = self.end_time - time.monotonic(), False
            self.pause_b.set_text("Resume")
            self.msg.config(text="Turbulence. The clock is paused and landing is delayed.")
        else:
            self.end_time, self.running = time.monotonic() + self.remaining, True
            self.pause_b.set_text("Pause (turbulence)")

    def toggle_view(self):
        self.view = "route" if self.view == "follow" else "follow"
        self.view_b.set_text("View: " + self.view)

    def abort(self):
        if time.time() - self.abort_time < 3:
            self.running = False
            self.abort_b.set_text("Abort flight")
            self.show("idle")
            return
        self.abort_time = time.time()
        self.abort_b.set_text("Click again to abort")
        self.root.after(3000, lambda: self.abort_b.set_text("Abort flight"))

    def _update_hud(self):
        r = self.route
        rem = max(0, self.end_time - time.monotonic()) if self.running else self.remaining
        p = max(0.0, min(1.0, 1 - rem / self.total))
        f = flight_profile(p)
        self.rem_l.config(text=fmt(rem))
        self.stat["alt"].config(text="%.1f" % (min(11.2, 4 + r["min"] / 18) * f))
        self.stat["spd"].config(text=str(round(220 + (min(880, 520 + r["min"] * 2.2) - 220) * f)))
        self.stat["dst"].config(text=f"{round(r['km'] * p):,}")
        self.pb.delete("all")
        self.pb.create_rectangle(0, 0, self.pb.winfo_width() * p, 8, fill=AMBER, outline="")
        if self.running:
            self.msg.config(text=flight_stage(p))
        self.root.title(f"{fmt(rem)} to {r['t']}")

    def _landed(self):
        r = self.route
        dest = AIRPORTS[r["t"]][0]
        self.running = False
        self.sessions_done += 1
        self.play_alarm("study", f"Beep. Landed in {dest}. Layover started.")
        self.aT.config(text=f"Landed in {dest}")
        self.aS.config(text=f"You studied {fmt_minutes(self.mins)} and flew {r['km']:,} km. "
                            f"Flights completed: {self.sessions_done}.")
        self.lay_total = break_seconds(self.mins * 60.0)
        self.lay_end, self.lay_on = time.monotonic() + self.lay_total, True
        self.aM.config(text="Layover: stretch, drink water, rest your eyes.")
        self.show("arr")

    def _end_layover(self):
        self.lay_on = False
        self.play_alarm("break", "Beep. Layover is over. Ready for the next flight.")
        self.lay_l.config(text="00:00")
        self.aM.config(text="Layover over. Ready for the next flight?")
        self.lb.delete("all")
        self.lb.create_rectangle(0, 0, self.lb.winfo_width(), 8, fill=AMBER, outline="")
        self.root.title("Study Flight")

    def skip_layover(self):
        if self.lay_on:
            self.lay_on = False
            self.lay_l.config(text="00:00")
            self.aM.config(text="Layover skipped. Ready for the next flight?")
            self.root.title("Study Flight")

    def _tick(self):
        self.root.after(250, self._tick)
        if self.land_msg:
            self.note.config(text=self.land_msg)
            self.land_msg = None
        if self.phase == "fly":
            if self.running and self.end_time - time.monotonic() <= 0:
                self._landed()
                return
            self._update_hud()
        elif self.phase == "arr" and self.lay_on:
            left = self.lay_end - time.monotonic()
            if left <= 0:
                self._end_layover()
                return
            self.lay_l.config(text=fmt(left))
            self.lb.delete("all")
            self.lb.create_rectangle(0, 0, self.lb.winfo_width() * (1 - left / self.lay_total), 8,
                                     fill=AMBER, outline="")
            self.root.title(f"{fmt(left)} layover")

    def _load_land(self):
        try:
            if not os.path.exists(LAND_FILE):
                urllib.request.urlretrieve(LAND_URL, LAND_FILE)
            with open(LAND_FILE, encoding="utf-8") as fh:
                rings = decode_land(json.load(fh))
            if rings:
                self.land = self._pack_rings(rings)
        except Exception as e:
            hint = " On a Mac, run 'Install Certificates.command' from your Python folder." \
                if "CERTIFICATE" in str(e).upper() else ""
            self.land_msg = "Using built-in satellite map (110m download skipped)." + hint

    @staticmethod
    def _graticule():
        lines = []
        for lon in range(-180, 180, 30):
            lines.append(([prep(lon, la) for la in range(-88, 89, 4)], lon, 0.0))
        for lat in range(-60, 61, 30):
            lines.append(([prep(lo, lat) for lo in range(-180, 181, 4)], 0.0, float(lat)))
        return lines

    def _target(self, w, h):
        r, m = self.route, min(w, h)
        mid = interp(r["a"], r["b"], 0.5)
        if self.phase == "fly" and self.view == "follow":
            return interp(r["a"], r["b"], self.p), 0.44 * m
        if self.phase == "arr":
            return r["b"], 0.42 * m
        span = max(0.35, min(1.35, r["ang"] * 0.85))
        return mid, 0.36 * m / math.sin(span)

    def _frame(self):
        self.root.after(70, self._frame)
        if not self.route:
            return
        w, h = self.cv.winfo_width(), self.cv.winfo_height()
        if w < 50 or h < 50:
            return
        now = time.time()
        dt, self.last = min(0.2, now - self.last), now
        if self.phase == "fly":
            rem = max(0, self.end_time - time.monotonic()) if self.running else self.remaining
            self.p = max(0.0, min(1.0, 1 - rem / self.total))
        else:
            self.p = 1.0 if self.phase == "arr" else 0.0

        r = self.route
        c, k = self._target(w, h)
        if self.cam is None:
            self.cam = [c[0], c[1], k]
        e = 1 - math.exp(-dt * 3)
        self.cam[0] += ((c[0] - self.cam[0] + 540) % 360 - 180) * e
        self.cam[1] += (c[1] - self.cam[1]) * e
        self.cam[2] *= (k / self.cam[2]) ** e
        lon0, lat0, K = self.cam
        cx, cy = w / 2, h / 2
        s0, c0, sp0, cp0 = prep(lon0, lat0)

        sun_lon, sun_lat = sun_position(now + self.time_offset_h * 3600)
        sun_vec = vec3(sun_lon, sun_lat)
        sea_col = satellite_sea_color(dot3(vec3(lon0, lat0), sun_vec))

        def pr(p):
            sl, cl, sp, cp = p
            cd = cl * c0 + sl * s0
            return cp * (sl * c0 - cl * s0), cp0 * sp - sp0 * cp * cd, sp0 * sp + cp0 * cp * cd

        cv = self.cv
        cv.delete("all")

        for rad_mul, col, width in ((1.055, "#08182c", 4), (1.03, "#10375c", 3), (1.012, "#2a7ab8", 2)):
            g = K * rad_mul
            cv.create_oval(cx - g, cy - g, cx + g, cy + g, fill="", outline=col, width=width)

        cv.create_oval(cx - K, cy - K, cx + K, cy + K, fill=sea_col, outline="#1c4e78", width=1)

        def polyline(points, color, width, dash=None):
            run = []
            for p in points + [None]:
                if p is not None:
                    x, y, v = pr(p)
                    if v > 0:
                        run.append((cx + K * x, cy - K * y))
                        continue
                if len(run) > 1:
                    cv.create_line(run, fill=color, width=width, dash=dash)
                run = []

        for pts, glon, glat in self.grat:
            g_dot = dot3(vec3(glon, glat), sun_vec)
            grid_col = _mix_hex("#0d2238", "#1d486b", max(0.0, min(1.0, (g_dot + 0.15) / 0.35)))
            polyline(pts, grid_col, 1)

        if self.land:
            for raw_pts, prep_pts in self.land:
                pts, vis = [], False
                dot_sum = 0.0
                lon_sum = 0.0
                lat_sum = 0.0
                for (lo, la), p in zip(raw_pts, prep_pts):
                    dot_sum += dot3(vec3(lo, la), sun_vec)
                    lon_sum += lo
                    lat_sum += la
                    x, y, v = pr(p)
                    if v > 0:
                        vis = True
                    else:
                        d = math.hypot(x, y) or 1
                        x, y = x / d, y / d
                    pts.append((cx + K * x, cy - K * y))
                if not vis or len(pts) < 3:
                    continue
                xs, ys = [q[0] for q in pts], [q[1] for q in pts]
                if max(xs) < 0 or min(xs) > w or max(ys) < 0 or min(ys) > h:
                    continue
                cnt = max(1, len(raw_pts))
                land_col, coast_col = satellite_land_colors(lon_sum / cnt, lat_sum / cnt, dot_sum / cnt)
                cv.create_polygon(pts, fill=land_col, outline=coast_col, width=1)

        n = 80
        polyline([prep(*interp(r["a"], r["b"], i / n)) for i in range(n + 1)], "#a8dcf8", 2, dash=(5, 5))
        if self.p > 0:
            m = max(2, math.ceil(self.p * n))
            polyline([prep(*interp(r["a"], r["b"], i / m * self.p)) for i in range(m + 1)], AMBER, 4)

        for code, p in ((r["f"], r["pa"]), (r["t"], r["pb"])):
            x, y, v = pr(p)
            if v > 0.05:
                sx, sy = cx + K * x, cy - K * y
                cv.create_oval(sx - 6, sy - 6, sx + 6, sy + 6, fill=AMBER if code == r["t"] else SKY,
                               outline="#050b14", width=1.5)
                cv.create_text(sx + 10, sy - 13, text=code, anchor="w", fill=TEXT, font=(FONT, 12, "bold"))

        cur_pt = interp(r["a"], r["b"], self.p)
        x, y, v = pr(prep(*cur_pt))
        if v > -0.05:
            q1 = pr(prep(*interp(r["a"], r["b"], max(0, self.p - 0.003))))
            q2 = pr(prep(*interp(r["a"], r["b"], min(1, self.p + 0.003))))
            th = math.atan2(q2[0] - q1[0], q2[1] - q1[1])
            alt_scale = 1.0 + 0.35 * flight_profile(self.p)
            s = (1.05 if (self.phase == "fly" and self.view == "route") else 1.75) * alt_scale
            sx, sy = cx + K * x, cy - K * y
            shape = [(sx + s * (px * math.cos(th) - py * math.sin(th)),
                      sy + s * (px * math.sin(th) + py * math.cos(th))) for px, py in PLANE]
            cv.create_polygon(shape, fill="#ffffff", outline=AMBER, width=1.2)

        if self.phase in ("fly", "arr"):
            cv.create_text(cx, 22, text=f"{self.ticket.get('no', '')}   {AIRPORTS[r['f']][0]} to {AIRPORTS[r['t']][0]}",
                           fill=TEXT, font=(FONT, 15, "bold"))


if __name__ == "__main__":
    if tk is None:
        sys.exit("tkinter is not installed. On Ubuntu/Debian run: sudo apt install python3-tk\n"
                 "No window available? Use the terminal version instead: python3 cli_timer.py 25")
    try:
        root = tk.Tk()
    except tk.TclError:
        sys.exit("Could not open a window (no display found).\n"
                 "Use the terminal version instead: python3 cli_timer.py 25")
    PomodoroApp(root)
    root.mainloop()