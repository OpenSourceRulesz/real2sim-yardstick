"""Stage 7 tests: statistics helpers, analytic tasks, surrogate CEM."""
import importlib.util
import math
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "stage7_tasks", Path(__file__).resolve().parents[1] / "scripts" / "stage7_tasks.py")
s7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s7)


class TestStats(unittest.TestCase):
    def test_wilson_bounds(self):
        self.assertAlmostEqual(s7.wilson(6, 6)[0], 0.61, places=2)
        self.assertEqual(s7.wilson(6, 6)[1], 1.0)
        self.assertEqual(s7.wilson(0, 6)[0], 0.0)
        self.assertAlmostEqual(s7.wilson(0, 6)[1], 0.39, places=2)
        lo, hi = s7.wilson(120, 240)
        self.assertLess(lo, 0.5)
        self.assertGreater(hi, 0.5)

    def test_bootstrap_degenerate_and_deterministic(self):
        self.assertEqual(s7.bootstrap_mean_ci([3.0] * 6, seed=1), [3.0, 3.0])
        a = s7.bootstrap_mean_ci([1, 2, 3, 4, 5, 100], seed=7)
        b = s7.bootstrap_mean_ci([1, 2, 3, 4, 5, 100], seed=7)
        self.assertEqual(a, b)
        self.assertLess(a[0], a[1])


class TestAnalyticTasks(unittest.TestCase):
    def test_exact_beats_biased_and_deterministic(self):
        for fn, exact in [(s7.task_drop, "exact_e0.40"), (s7.task_push, "exact_mu0.50"),
                          (s7.task_stack, "exact_com")]:
            r1, r2 = fn(n=120), fn(n=120)
            self.assertEqual(r1, r2)  # fixed seed, paired trials
            rates = {k: c["success_rate"] for k, c in r1["cells"].items()}
            self.assertEqual(max(rates, key=rates.get), exact)
            for c in r1["cells"].values():
                self.assertEqual(c["n"], 120)

    def test_articulated_hard_stop_distinguishes_over_limit(self):
        r = s7.task_articulated(n=240)
        self.assertEqual(r["cells"]["exact_limit100"]["hard_stop_rate"], 0.0)
        self.assertGreater(r["cells"]["over_limit130"]["hard_stop_rate"], 0.2)
        self.assertLess(r["cells"]["over_limit130"]["success_rate"],
                        r["cells"]["exact_limit100"]["success_rate"])


class TestSurrogateCEM(unittest.TestCase):
    WORLDS = {
        "rigid": {"drift_mm": [0.24, 0.42], "sink_mm": -15.42, "tilt_deg": 1.23},
        "hybrid_E5e3": {"drift_mm": [-2.72, -12.0], "sink_mm": -63.76, "tilt_deg": 3.64},
        "hybrid_E5e4": {"drift_mm": [0.37, -0.01], "sink_mm": -24.74, "tilt_deg": 1.57},
        "hybrid_E5e5": {"drift_mm": [0.46, 0.81], "sink_mm": -17.71, "tilt_deg": 1.27},
    }
    OFFSETS = [(30, 40), (-50, -20), (50, -40), (-20, 50),
               (0, 0), (-40, 30), (10, -60), (-60, 10)]

    def test_interp_midpoint(self):
        mid = s7.interp_world(self.WORLDS, math.sqrt(5e3 * 5e4))
        self.assertAlmostEqual(mid["sink_mm"], (-63.76 - 24.74) / 2, places=6)

    def test_objectives_ordering(self):
        per_world = [[1.0, 2.0], [12.0, 14.0]]
        self.assertLess(s7.objective_value("mean", per_world),
                        s7.objective_value("worst_case", per_world))
        self.assertGreater(s7.objective_value("gate", per_world), 0)

    def test_best_so_far_never_worse_than_scripted(self):
        for obj in ("mean", "worst_case", "cvar80", "gate"):
            run = s7.cem_train(obj, self.WORLDS, self.OFFSETS, seed=42,
                               pop=16, gens=6)
            scripted = s7.objective_value(obj, [
                [s7.surrogate_xy([1, 0, 0], off, self.WORLDS[w]["drift_mm"])
                 for off in self.OFFSETS] for w in s7.TRAIN_WORLDS])
            self.assertLessEqual(run["train_objective_best_so_far"], scripted + 1e-9)

    def test_worst_case_learns_compromise_bias(self):
        run = s7.cem_train("worst_case", self.WORLDS, self.OFFSETS, seed=42,
                           pop=32, gens=15)
        self.assertGreater(run["theta_best_so_far"][2], 3.0)  # bz compensates soft drift


if __name__ == "__main__":
    unittest.main()
