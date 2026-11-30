"""Run with:  python3 test_timer.py"""

import subprocess
import sys
import unittest

from timer_logic import break_seconds, format_time, parse_minutes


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


def run_cli(*args, stdin=""):
    return subprocess.run([sys.executable, "cli_timer.py", *args],
                          input=stdin, capture_output=True, text=True, timeout=30)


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
        r = run_cli("0.05")             # 3 s study, 0.6 s break
        self.assertEqual(r.returncode, 0)
        self.assertIn("Break over", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)