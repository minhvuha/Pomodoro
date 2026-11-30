import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from timer_logic import break_seconds, format_time, parse_minutes
import pomodoro_timer as pt
from pomodoro_timer import (
    AIRPORTS,
    FALLBACK_LAND,
    ROUTES,
    angle_between,
    decode_land,
    flight_profile,
    flight_stage,
    fmt_minutes,
    interp,
    pick_routes,
    route_minutes,
    satellite_land_colors,
    satellite_sea_color,
    sun_position,
)


class LogicTests(unittest.TestCase):
    def test_break_formula(self):
        self.assertEqual(break_seconds(25 * 60), 5 * 60)
        self.assertEqual(break_seconds(50 * 60), 10 * 60)
        self.assertAlmostEqual(break_seconds(30), 6)

    def test_format_time(self):
        self.assertEqual(format_time(0), "00:00")
        self.assertEqual(format_time(300), "05:00")
        self.assertEqual(format_time(1500), "25:00")
        self.assertEqual(format_time(-5), "00:00")

    def test_valid_input(self):
        self.assertEqual(parse_minutes("25"), 25)
        self.assertEqual(parse_minutes("  0.5 "), 0.5)
        self.assertEqual(parse_minutes("0,5"), 0.5)
        self.assertEqual(parse_minutes("600"), 600)

    def test_bad_input(self):
        for bad in ["", "   ", None, "abc", "0", "-5", "601", "inf", "nan", "1e9", "5 min"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    parse_minutes(bad)


class FlightTests(unittest.TestCase):
    def test_every_route_uses_known_airports(self):
        for a, b, minutes in ROUTES:
            self.assertIn(a, AIRPORTS)
            self.assertIn(b, AIRPORTS)
            self.assertGreater(minutes, 0)

    def test_route_matches_study_time(self):
        ranked_120 = pick_routes(120)
        self.assertEqual(ranked_120[0][2], 120)
        self.assertGreater(len(ranked_120), 100)
        best_100 = pick_routes(100)[0][2]
        self.assertLessEqual(abs(best_100 - 100), 5)

    def test_custom_route_minutes(self):
        mins_real, is_real = route_minutes("LAX", "SEA")
        self.assertTrue(is_real)
        self.assertGreater(mins_real, 0)

        mins_est, is_est = route_minutes("SIN", "JFK")
        self.assertFalse(is_est)
        self.assertGreater(mins_est, 100)

    def test_great_circle_distance(self):
        jfk = (AIRPORTS["JFK"][2], AIRPORTS["JFK"][1])
        bos = (AIRPORTS["BOS"][2], AIRPORTS["BOS"][1])
        km = angle_between(jfk, bos) * 6371
        self.assertTrue(250 < km < 330, km)
        self.assertAlmostEqual(angle_between(jfk, jfk), 0)

    def test_interpolation_endpoints_and_middle(self):
        a, b = (0.0, 0.0), (90.0, 0.0)
        for t, expected in ((0, a), (1, b)):
            lon, lat = interp(a, b, t)
            self.assertAlmostEqual(lon, expected[0], places=6)
            self.assertAlmostEqual(lat, expected[1], places=6)
        lon, lat = interp(a, b, 0.5)
        self.assertAlmostEqual(lon, 45, places=6)
        self.assertAlmostEqual(lat, 0, places=6)

    def test_flight_profile_and_stage(self):
        self.assertEqual(flight_profile(0), 0)
        self.assertEqual(flight_profile(1), 0)
        self.assertEqual(flight_profile(0.5), 1)
        self.assertIn("takeoff", flight_stage(0.01).lower())
        self.assertIn("cruising", flight_stage(0.5).lower())
        self.assertIn("descent", flight_stage(0.9).lower())

    def test_fmt_minutes(self):
        self.assertEqual(fmt_minutes(0.5), "30 s")
        self.assertEqual(fmt_minutes(5), "5 min")
        self.assertEqual(fmt_minutes(125), "2 h 5 min")

    def test_fallback_land_and_decode_land_square(self):
        self.assertGreater(len(FALLBACK_LAND), 10)
        topo = {
            "transform": {"scale": [1, 1], "translate": [0, 0]},
            "arcs": [[[0, 0], [10, 0], [0, 10], [-10, 0], [0, -10]]],
            "objects": {
                "land": {
                    "type": "GeometryCollection",
                    "geometries": [{"type": "Polygon", "arcs": [[0]]}],
                }
            },
        }
        rings = decode_land(topo)
        self.assertEqual(len(rings), 1)
        self.assertEqual(rings[0][:3], [(0, 0), (10, 0), (10, 10)])

    def test_sun_and_satellite_colors(self):
        lon, lat = sun_position(1_700_000_000)
        self.assertTrue(-180.0 <= lon <= 180.0)
        self.assertTrue(-24.0 <= lat <= 24.0)

        sea_day = satellite_sea_color(0.8)
        sea_night = satellite_sea_color(-0.8)
        self.assertNotEqual(sea_day, sea_night)

        land_day_fill, _ = satellite_land_colors(10.0, 5.0, 0.8)
        land_night_fill, _ = satellite_land_colors(10.0, 5.0, -0.8)
        self.assertNotEqual(land_day_fill, land_night_fill)


def _can_run_tk():
    if pt.tk is None:
        return False
    try:
        root = pt.tk.Tk()
        root.withdraw()
        root.destroy()
        return True
    except Exception:
        return False


@unittest.skipUnless(_can_run_tk(), "Tkinter GUI not available in this environment")
class PomodoroGuiTests(unittest.TestCase):
    def setUp(self):
        self.root = pt.tk.Tk()
        self.root.withdraw()
        self.app = pt.PomodoroApp(self.root)
        self.app.sound_on = False
        self.app.voice_on = False

    def tearDown(self):
        self.app.running = False
        self.app.lay_on = False
        self.root.destroy()

    def test_minutes_chips_and_custom_route(self):
        self.app.set_minutes(25)
        self.assertEqual(self.app.mins, 25.0)
        self.assertEqual(self.app.phase, "idle")

        self.app.set_route_mode("custom")
        self.app.from_var.set("SIN")
        self.app.to_var.set("HND")
        self.app._on_custom_airport()
        self.assertEqual(self.app.route["f"], "SIN")
        self.assertEqual(self.app.route["t"], "HND")

        self.app.swap_airports()
        self.assertEqual(self.app.route["f"], "HND")
        self.assertEqual(self.app.route["t"], "SIN")

    def test_sun_clock_shift(self):
        self.app.shift_sun(4)
        self.assertEqual(self.app.time_offset_h, 4)
        self.app.shift_sun(-2)
        self.assertEqual(self.app.time_offset_h, 2)
        self.app.shift_sun(0, reset=True)
        self.assertEqual(self.app.time_offset_h, 0)

    def test_ticket_board_pause_and_land(self):
        self.app.set_minutes(0.05)
        self.app.print_ticket()
        self.assertEqual(self.app.phase, "ticket")

        self.app.board()
        self.assertEqual(self.app.phase, "fly")
        self.assertTrue(self.app.running)

        self.app.toggle_pause()
        self.assertFalse(self.app.running)
        self.app.toggle_pause()
        self.assertTrue(self.app.running)

        self.app._landed()
        self.assertEqual(self.app.phase, "arr")
        self.assertEqual(self.app.sessions_done, 1)


def run_cli(*args, stdin=""):
    return subprocess.run(
        [sys.executable, os.path.join(HERE, "cli_timer.py"), *args],
        input=stdin,
        capture_output=True,
        text=True,
        timeout=30,
    )


@unittest.skipUnless(os.path.exists(os.path.join(HERE, "cli_timer.py")), "cli_timer.py not found")
class CliTests(unittest.TestCase):
    def test_dry_run_prints_plan(self):
        r = run_cli("25", "--dry-run")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Study: 25:00", r.stdout)
        self.assertIn("Break: 05:00", r.stdout)

    def test_invalid_argument_exits_cleanly(self):
        for bad in ["abc", "0", "-5", "inf", "601"]:
            with self.subTest(bad=bad):
                r = run_cli(bad)
                self.assertEqual(r.returncode, 2)
                self.assertIn("Error", r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_empty_input_reprompts_then_accepts(self):
        r = run_cli("--dry-run", stdin="\nabc\n10\n")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Please enter the study time", r.stdout)
        self.assertIn("Break: 02:00", r.stdout)

    def test_no_input_at_all(self):
        r = run_cli(stdin="")
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("Traceback", r.stderr)

    def test_full_run_with_tiny_time(self):
        r = run_cli("0.05")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Break over", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)