# API reference

## `WasteOptimizerAPI`

- `seed_demo_data(bin_count, vehicle_count, seed_value)` — deterministic demo set.
- `add_bin(bin)` / `add_bin_dict(dict)`, `add_vehicle(...)`, `add_depot(depot)`.
- `service_due(threshold=None)` — bin ids at/above the service threshold,
  riskiest first.
- `optimize_routes(depot_id="depot-1", only_due=False, day=None)` — returns
  route count, stops, distance, load, CO2, load balance and route dicts.
- `assign_loads()` — greedy capacity assignment with unassigned list.
- `weekly_schedule()` — weekday entries within shift hours.
- `forecast(horizon, method)` — `linear`, `exponential` or `seasonal`.
- `analytics_summary()` — nested dict of bin/route/diversion/emissions stats.
- `report(format)` — `text`, `markdown`, `json` or `csv` string.
- `validate_all()` — `{"valid": bool, "errors": [...], ...}`.
- `collect(bin_ids)` — empty bins, returning collected kg per bin.
- `save(path)` / `load(path)` — JSON state round-trip.

Errors raise subclasses of `WasteOptimizerError` (`ValidationError`,
`NotFoundError`, `DuplicateError`, `PersistenceError`, ...).
