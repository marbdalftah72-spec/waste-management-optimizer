"""Runnable end-to-end demo: python3 examples/demo.py (with PYTHONPATH=src)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from waste_optimizer import WasteOptimizerAPI  # noqa: E402


def main():
    api = WasteOptimizerAPI()
    print("Seeded:", api.seed_demo_data(bin_count=24, vehicle_count=4))
    print("Service due:", api.service_due())
    plan = api.optimize_routes()
    print(json.dumps({k: v for k, v in plan.items() if k != "routes"}, indent=2))
    print("Forecast:", api.forecast(horizon=7))
    print(api.report(format="markdown"))


if __name__ == "__main__":
    main()
