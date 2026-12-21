"""Command-line interface: demo, optimize, report, forecast, validate."""
import argparse
import json
import sys

from .api import WasteOptimizerAPI


def build_parser():
    parser = argparse.ArgumentParser(prog="waste-optimizer",
                                     description="Waste Management Optimizer")
    sub = parser.add_subparsers(dest="command", required=True)

    demo = sub.add_parser("demo", help="seed demo data and run a full optimisation")
    demo.add_argument("--bins", type=int, default=24)
    demo.add_argument("--vehicles", type=int, default=4)

    opt = sub.add_parser("optimize", help="optimise collection routes")
    opt.add_argument("--bins", type=int, default=24)
    opt.add_argument("--vehicles", type=int, default=4)
    opt.add_argument("--only-due", action="store_true")

    rep = sub.add_parser("report", help="print an operations report")
    rep.add_argument("--bins", type=int, default=24)
    rep.add_argument("--vehicles", type=int, default=4)
    rep.add_argument("--format", choices=["text", "markdown", "json", "csv"],
                     default="text")

    fore = sub.add_parser("forecast", help="forecast waste generation")
    fore.add_argument("--days", type=int, default=14)
    fore.add_argument("--method", choices=["linear", "exponential", "seasonal"],
                      default="seasonal")

    val = sub.add_parser("validate", help="validate seeded demo data")
    val.add_argument("--bins", type=int, default=24)
    val.add_argument("--vehicles", type=int, default=4)

    sched = sub.add_parser("schedule", help="print a weekly collection schedule")
    sched.add_argument("--bins", type=int, default=24)
    sched.add_argument("--vehicles", type=int, default=4)
    return parser


def _seeded_api(args):
    api = WasteOptimizerAPI()
    api.seed_demo_data(bin_count=getattr(args, "bins", 24),
                       vehicle_count=getattr(args, "vehicles", 4))
    return api


def main(argv=None, out=None):
    out = out or sys.stdout
    args = build_parser().parse_args(argv)
    api = _seeded_api(args)

    if args.command == "demo":
        result = api.optimize_routes()
        print(f"Bins: {len(api.bins)}  Vehicles: {len(api.fleet)}", file=out)
        print(f"Routes: {result['route_count']}  Stops: {result['stops']}", file=out)
        print(f"Distance: {result['total_distance_km']} km  "
              f"Load: {result['total_load_kg']} kg  CO2: {result['co2_kg']} kg", file=out)
        print(api.report(format="text"), file=out)
    elif args.command == "optimize":
        print(json.dumps(api.optimize_routes(only_due=args.only_due),
                         indent=2), file=out)
    elif args.command == "report":
        api.optimize_routes()
        print(api.report(format=args.format), file=out)
    elif args.command == "forecast":
        print(json.dumps(api.forecast(horizon=args.days, method=args.method),
                         indent=2), file=out)
    elif args.command == "validate":
        result = api.validate_all()
        print(json.dumps(result, indent=2), file=out)
        return 0 if result["valid"] else 1
    elif args.command == "schedule":
        api.optimize_routes()
        print(json.dumps(api.weekly_schedule(), indent=2), file=out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
