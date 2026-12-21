import io
import json
import os
import tempfile
import unittest

from waste_optimizer import WasteOptimizerAPI
from waste_optimizer.cli import main as cli_main
from waste_optimizer.exceptions import PersistenceError
from waste_optimizer.persistence import load_state


class TestAPI(unittest.TestCase):
    def setUp(self):
        self.api = WasteOptimizerAPI()
        self.api.seed_demo_data(bin_count=24, vehicle_count=4)

    def test_seed_counts(self):
        self.assertEqual(len(self.api.bins), 24)
        self.assertEqual(len(self.api.fleet), 4)

    def test_optimize_routes(self):
        plan = self.api.optimize_routes()
        self.assertGreaterEqual(plan["route_count"], 1)
        self.assertEqual(plan["stops"], 24)
        self.assertGreater(plan["total_distance_km"], 0)

    def test_optimize_only_due(self):
        plan = self.api.optimize_routes(only_due=True)
        self.assertEqual(plan["stops"], len(self.api.service_due()))

    def test_assign_loads(self):
        result = self.api.assign_loads()
        assigned = sum(len(v) for v in result["assignment"].values())
        self.assertEqual(assigned + len(result["unassigned"]), 24)

    def test_weekly_schedule(self):
        self.api.optimize_routes()
        entries = self.api.weekly_schedule()
        self.assertTrue(entries)
        self.assertIn("day", entries[0])

    def test_forecast_methods(self):
        for method in ("linear", "exponential", "seasonal"):
            result = self.api.forecast(horizon=7, method=method)
            self.assertEqual(len(result["forecast_kg"]), 7)
        with self.assertRaises(ValueError):
            self.api.forecast(method="magic")

    def test_report_formats(self):
        self.api.optimize_routes()
        self.assertIn("Report", self.api.report("text"))
        self.assertIn("# Waste", self.api.report("markdown"))
        json.loads(self.api.report("json"))
        self.assertIn("route_id", self.api.report("csv"))

    def test_validate_all(self):
        result = self.api.validate_all()
        self.assertTrue(result["valid"])
        self.assertEqual(result["errors"], [])

    def test_analytics_summary_keys(self):
        self.api.optimize_routes()
        summary = self.api.analytics_summary()
        for key in ("bins", "routes", "diversion_rate", "co2_kg"):
            self.assertIn(key, summary)

    def test_collect(self):
        result = self.api.collect(["bin-001"])
        self.assertGreaterEqual(result["bin-001"], 0)
        self.assertEqual(self.api.bins.get("bin-001").fill_kg, 0.0)

    def test_add_bin_dict(self):
        self.api.add_bin_dict({
            "bin_id": "bin-extra",
            "location": {"latitude": 30.01, "longitude": 31.01},
            "capacity_kg": 240, "fill_kg": 120, "waste_type": "glass",
            "zone": "central",
        })
        self.assertIn("bin-extra", self.api.bins)


class TestPersistence(unittest.TestCase):
    def test_save_load_roundtrip(self):
        api = WasteOptimizerAPI()
        api.seed_demo_data(bin_count=10, vehicle_count=2)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "state.json")
            api.save(path)
            clone = WasteOptimizerAPI()
            counts = clone.load(path)
            self.assertEqual(counts, {"bins": 10, "vehicles": 2, "depots": 1})
            self.assertEqual(clone.bins.get("bin-001").bin_id, "bin-001")

    def test_load_missing_raises(self):
        with self.assertRaises(PersistenceError):
            load_state("/nonexistent/definitely/missing.json")


class TestCLI(unittest.TestCase):
    def run_cli(self, argv):
        out = io.StringIO()
        code = cli_main(argv, out=out)
        return code, out.getvalue()

    def test_demo(self):
        code, text = self.run_cli(["demo", "--bins", "12", "--vehicles", "2"])
        self.assertEqual(code, 0)
        self.assertIn("Routes:", text)

    def test_optimize_json(self):
        code, text = self.run_cli(["optimize", "--bins", "12"])
        self.assertEqual(code, 0)
        self.assertIn("route_count", json.loads(text))

    def test_report_markdown(self):
        code, text = self.run_cli(["report", "--format", "markdown"])
        self.assertEqual(code, 0)
        self.assertIn("# Waste", text)

    def test_forecast(self):
        code, text = self.run_cli(["forecast", "--days", "5"])
        self.assertEqual(len(json.loads(text)["forecast_kg"]), 5)

    def test_validate(self):
        code, text = self.run_cli(["validate"])
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(text)["valid"])

    def test_schedule(self):
        code, text = self.run_cli(["schedule", "--bins", "12"])
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(text))


if __name__ == "__main__":
    unittest.main()
