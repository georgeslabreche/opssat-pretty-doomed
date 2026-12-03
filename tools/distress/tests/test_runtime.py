"""Unit tests for tools/distress/runtime.py.

Run from tools/distress: python3 -m unittest discover -s tests
"""

import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import runtime  # noqa: E402

T0 = datetime.datetime(2026, 12, 1, 11, 27, 15)
SECOND = datetime.timedelta(seconds=1)
STEP_BACK = datetime.timedelta(seconds=58)


class ClockStepsTest(unittest.TestCase):
    def test_a_steady_clock_has_no_steps(self):
        self.assertEqual(runtime.clock_steps([T0, T0 + SECOND, T0 + 2 * SECOND]), [])

    def test_a_backward_step_gives_its_time_and_its_length_with_the_sample_period(self):
        # The sample after the step is one period (1 s) after the sample before it,
        # so a 58 s jump back between the time stamps is a 59 s step of the clock.
        times = [T0, T0 + SECOND, T0 + SECOND - STEP_BACK]
        self.assertEqual(runtime.clock_steps(times), [(T0 + SECOND, 59.0)])

    def test_a_forward_gap_is_not_a_step(self):
        self.assertEqual(runtime.clock_steps([T0, T0 + 30 * SECOND]), [])


class RunSecondsTest(unittest.TestCase):
    def test_a_step_in_the_span_of_the_model_is_added(self):
        span = (T0 - 60 * SECOND, T0 + 60 * SECOND)
        self.assertEqual(runtime.run_seconds(3561.0, span, [(T0, 58.0)], only_model=False), 3619.0)

    def test_a_step_outside_the_span_of_the_model_is_not_added(self):
        span = (T0 + 60 * SECOND, T0 + 120 * SECOND)
        self.assertEqual(runtime.run_seconds(100.0, span, [(T0, 58.0)], only_model=False), 100.0)

    def test_the_only_model_of_a_run_gets_all_the_steps(self):
        self.assertEqual(runtime.run_seconds(100.0, None, [(T0, 58.0)], only_model=True), 158.0)

    def test_no_exit_time_stays_unknown(self):
        self.assertIsNone(runtime.run_seconds(None, None, [(T0, 58.0)], only_model=True))


if __name__ == "__main__":
    unittest.main()
