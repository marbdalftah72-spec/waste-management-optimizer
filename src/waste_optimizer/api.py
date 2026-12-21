"""API-like facade wiring every subsystem behind one object."""
from . import analytics, emissions, forecasting, persistence, reporting, scheduling, seed
from .bins import BinManager
from .config import OptimizerConfig
from .fleet import FleetManager
from .models import Coordinates, Depot, Vehicle, WasteBin
from .optimization import greedy_assign, load_balance_score
from .routing import plan_routes
from .utils import round2
from .validation import collect_errors, validate_bin, validate_vehicle


class WasteOptimizerAPI:
    """Programmatic interface: register data, optimise, forecast, report."""

    def __init__(self, config=None):
        self.config = config or OptimizerConfig()
        self.config.validate()
        self.bins = BinManager(self.config)
        self.fleet = FleetManager()
        self.depots = {}
        self.routes = []
        self.history = []

    # -- registration -----------------------------------------------------
    def add_bin(self, bin_obj):
        return self.bins.add(bin_obj)

    def add_bin_dict(self, data):
        return self.bins.add(WasteBin.from_dict(data))

    def add_vehicle(self, vehicle):
        return self.fleet.add(vehicle)

    def add_vehicle_dict(self, data):
        return self.fleet.add(Vehicle.from_dict(data))

    def add_depot(self, depot):
        self.depots[depot.depot_id] = depot
        return depot

    def seed_demo_data(self, bin_count=24, vehicle_count=4, seed_value=42):
        self.add_depot(seed.default_depot())
        for bin_obj in seed.generate_bins(bin_count, seed=seed_value):
            self.bins.add(bin_obj, replace=True)
        for vehicle in seed.generate_vehicles(vehicle_count):
            self.fleet.add(vehicle, replace=True)
        self.history = seed.historical_series()
        return {"bins": len(self.bins), "vehicles": len(self.fleet),
                "depots": len(self.depots)}

    # -- operations -------------------------------------------------------
    def service_due(self, threshold=None):
        return [b.bin_id for b in self.bins.service_due(threshold)]

    def optimize_routes(self, depot_id="depot-1", only_due=False, day=None):
        depot = self.depots.get(depot_id) or seed.default_depot()
        self.depots.setdefault(depot.depot_id, depot)
        pool = self.bins.service_due() if only_due else self.bins.all()
        vehicles = self.fleet.available(day)
        self.routes = plan_routes(depot, pool, vehicles, self.config)
        vehicles_by_id = {v.vehicle_id: v for v in vehicles}
        return {
            "route_count": len(self.routes),
            "stops": sum(r.stop_count for r in self.routes),
            "total_distance_km": round2(sum(r.distance_km for r in self.routes)),
            "total_load_kg": round2(sum(r.load_kg for r in self.routes)),
            "co2_kg": emissions.fleet_co2_kg(self.routes, vehicles_by_id),
            "load_balance": round2(load_balance_score([r.load_kg for r in self.routes])),
            "routes": [r.to_dict() for r in self.routes],
        }

    def assign_loads(self):
        return greedy_assign(self.bins.all(), self.fleet.available())

    def weekly_schedule(self):
        if not self.routes:
            self.optimize_routes()
        entries = scheduling.build_weekly_schedule(self.routes, config=self.config)
        return [entry.to_dict() for entry in entries]

    def forecast(self, horizon=14, method="seasonal"):
        series = self.history or seed.historical_series()
        if method == "linear":
            values = forecasting.forecast_linear(series, horizon)
        elif method == "exponential":
            values = forecasting.forecast_exponential(series, horizon)
        elif method == "seasonal":
            values = forecasting.forecast_seasonal(series, horizon)
        else:
            raise ValueError(f"unknown forecast method: {method}")
        return {"method": method, "horizon_days": horizon,
                "forecast_kg": [round2(v) for v in values]}

    def analytics_summary(self):
        bins = self.bins.all()
        vehicles_by_id = {v.vehicle_id: v for v in self.fleet.all()}
        by_type = analytics.fill_by_type(bins)
        return reporting.summary_dict(
            analytics.fill_statistics(bins),
            analytics.route_statistics(self.routes),
            extra={
                "diversion_rate": analytics.diversion_rate(bins),
                "fill_by_type_kg": by_type,
                "fill_by_zone": analytics.fill_by_zone(bins),
                "co2_kg": emissions.fleet_co2_kg(self.routes, vehicles_by_id),
                "diversion_savings_kg_co2e": emissions.diversion_savings_kg(by_type),
                "vehicle_utilisation": analytics.vehicle_utilisation(
                    self.routes, self.fleet.all()),
            },
        )

    def report(self, format="text"):
        if not self.routes:
            self.optimize_routes()
        return reporting.render(self.analytics_summary(), fmt=format,
                                routes=self.routes, bins=self.bins.all())

    def validate_all(self):
        checks = [lambda b=b: validate_bin(b) for b in self.bins.all()]
        checks += [lambda v=v: validate_vehicle(v) for v in self.fleet.all()]
        errors = collect_errors(checks)
        return {"valid": not errors, "errors": errors,
                "bins": len(self.bins), "vehicles": len(self.fleet)}

    def collect(self, bin_ids):
        return self.bins.empty_bins(bin_ids)

    # -- persistence ------------------------------------------------------
    def save(self, path):
        return persistence.save_state(path, self.bins.all(), self.fleet.all(),
                                      list(self.depots.values()), self.config)

    def load(self, path):
        state = persistence.load_state(path)
        self.bins = BinManager(self.config)
        self.fleet = FleetManager()
        self.depots = {}
        for bin_obj in state["bins"]:
            self.bins.add(bin_obj)
        for vehicle in state["vehicles"]:
            self.fleet.add(vehicle)
        for depot in state["depots"]:
            self.add_depot(depot)
        if state.get("config"):
            self.config = OptimizerConfig.from_dict(state["config"])
        return {"bins": len(self.bins), "vehicles": len(self.fleet),
                "depots": len(self.depots)}
