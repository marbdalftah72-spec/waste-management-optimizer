# Waste Management Optimizer

By Ammar — AI Engineer

A runnable standard-library-only Python platform for municipal and
commercial waste operations: bin monitoring, fleet management, route
optimisation, collection scheduling, demand forecasting, emissions accounting,
analytics, reporting, persistence, a programmatic API and a command-line
interface.

No third-party dependencies. Python 3.10+.

## Features

- **Domain models** — bins, vehicles, depots, tasks, routes, schedules with
  typed dataclasses and enums (`models.py`).
- **Validation** — coordinate, capacity, fill-level, time-window and
  identifier validation with structured errors (`validation.py`).
- **Bin management** — registration, fill simulation, overflow-risk scoring,
  priority queues, service-due detection (`bins.py`).
- **Fleet management** — vehicle registration, availability, maintenance
  windows, capacity accounting (`fleet.py`).
- **Routing** — nearest-neighbour construction, 2-opt improvement, haversine
  and Euclidean distances, capacity-aware route splitting (`routing.py`).
- **Optimisation** — first-fit-decreasing bin packing, greedy assignment,
  load balancing across vehicles (`optimization.py`).
- **Scheduling** — daily/weekly collection schedules, time-window checks,
  shift planning (`scheduling.py`).
- **Forecasting** — moving average, linear regression, exponential smoothing,
  seasonal indices (`forecasting.py`).
- **Emissions** — CO2 estimation per route/vehicle, diversion savings
  (`emissions.py`).
- **Analytics** — fill statistics, diversion/recycling rates, utilisation
  (`analytics.py`).
- **Reporting** — text, Markdown, JSON and CSV reports (`reporting.py`).
- **Persistence** — JSON repository save/load with round-trip fidelity
  (`persistence.py`).
- **API facade** — one `WasteOptimizerAPI` object wiring every subsystem
  (`api.py`).
- **CLI** — `demo`, `optimize`, `report`, `forecast`, `validate` subcommands
  (`cli.py`).

## Quick start

```bash
cd project59-waste-management-optimizer
PYTHONPATH=src python3 -m waste_optimizer demo
PYTHONPATH=src python3 -m waste_optimizer optimize --bins 24 --vehicles 4
PYTHONPATH=src python3 -m waste_optimizer forecast --days 14
PYTHONPATH=src python3 -m waste_optimizer report --format markdown
PYTHONPATH=src python3 -m waste_optimizer validate
```

## Python API

```python
from waste_optimizer import WasteOptimizerAPI

api = WasteOptimizerAPI()
api.seed_demo_data(bin_count=24, vehicle_count=4)
plan = api.optimize_routes()
print(plan["route_count"], plan["total_distance_km"])
print(api.report(format="markdown"))
```

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Layout

```
src/waste_optimizer/   package (12+ modules)
tests/                 unittest suite (50+ tests)
docs/                  architecture, API, CLI and algorithm notes
examples/              runnable demo script
```

## License

MIT License.


## 📸 Project Snapshot

![Waste Management Optimizer project cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Waste%20Management%20Optimizer&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Waste Management Optimizer repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=waste-management-optimizer&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
