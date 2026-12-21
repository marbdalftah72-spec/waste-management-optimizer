import unittest

from waste_optimizer.bins import BinManager
from waste_optimizer.exceptions import DuplicateError, NotFoundError
from waste_optimizer.fleet import FleetManager
from waste_optimizer.models import (Coordinates, Depot, Vehicle, WasteBin,
                                    WasteType)
from waste_optimizer.optimization import (estimate_trips, first_fit_decreasing,
                                          greedy_assign, load_balance_score,
                                          utilisation)
from waste_optimizer.routing import (nearest_neighbour_order, plan_routes,
                                     route_distance_km, split_by_capacity,
                                     two_opt)


def make_bin(i, fill=100.0, lat=30.0, lon=31.0, **kw):
    return WasteBin(bin_id=f"bin-{i}", location=Coordinates(lat, lon),
                    capacity_kg=200.0, fill_kg=fill, **kw)


class TestBins(unittest.TestCase):
    def setUp(self):
        self.mgr = BinManager()
        self.mgr.add(make_bin(1, fill=190.0, zone="north"))
        self.mgr.add(make_bin(2, fill=50.0, zone="south",
                              waste_type=WasteType.ORGANIC))

    def test_add_get_len(self):
        self.assertEqual(len(self.mgr), 2)
        self.assertIn("bin-1", self.mgr)

    def test_duplicate_rejected(self):
        with self.assertRaises(DuplicateError):
            self.mgr.add(make_bin(1))

    def test_missing_raises(self):
        with self.assertRaises(NotFoundError):
            self.mgr.get("nope")

    def test_remove(self):
        self.mgr.remove("bin-2")
        self.assertEqual(len(self.mgr), 1)

    def test_by_zone_and_type(self):
        self.assertEqual(len(self.mgr.by_zone("north")), 1)
        self.assertEqual(len(self.mgr.by_type("organic")), 1)
        self.assertEqual(self.mgr.zones(), ["north", "south"])

    def test_service_due_threshold(self):
        due = self.mgr.service_due(0.7)
        self.assertEqual([b.bin_id for b in due], ["bin-1"])

    def test_overflow_risk_ordering(self):
        self.assertGreater(self.mgr.overflow_risk(self.mgr.get("bin-1")),
                           self.mgr.overflow_risk(self.mgr.get("bin-2")))

    def test_simulate_days(self):
        mgr = BinManager()
        mgr.add(make_bin(9, fill=180.0, daily_fill_rate_kg=20.0))
        became = mgr.simulate_days(1)
        self.assertEqual(became, ["bin-9"])

    def test_totals(self):
        self.assertEqual(self.mgr.total_fill_kg(), 240.0)
        self.assertEqual(self.mgr.total_capacity_kg(), 400.0)
        self.assertAlmostEqual(self.mgr.average_fill_ratio(), 0.6)

    def test_empty_bins(self):
        result = self.mgr.empty_bins(["bin-1"])
        self.assertEqual(result["bin-1"], 190.0)


class TestFleet(unittest.TestCase):
    def setUp(self):
        self.fleet = FleetManager()
        self.fleet.add(Vehicle("vehicle-1", capacity_kg=5000.0))
        self.fleet.add(Vehicle("vehicle-2", capacity_kg=2000.0))

    def test_available_and_capacity(self):
        self.assertEqual(len(self.fleet.available()), 2)
        self.assertEqual(self.fleet.total_capacity_kg(), 7000.0)

    def test_maintenance_excludes(self):
        self.fleet.schedule_maintenance("vehicle-1", "monday")
        self.assertEqual([v.vehicle_id for v in self.fleet.available("monday")],
                         ["vehicle-2"])
        self.assertEqual(self.fleet.maintenance_days("vehicle-1"), ["monday"])

    def test_smallest_sufficient(self):
        self.assertEqual(self.fleet.smallest_sufficient(1500).vehicle_id, "vehicle-2")
        self.assertIsNone(self.fleet.smallest_sufficient(9000))

    def test_set_available(self):
        self.fleet.set_available("vehicle-1", False)
        self.assertEqual(len(self.fleet.available()), 1)

    def test_duplicate_and_missing(self):
        with self.assertRaises(DuplicateError):
            self.fleet.add(Vehicle("vehicle-1"))
        with self.assertRaises(NotFoundError):
            self.fleet.remove("ghost")


class TestRoutingOptimization(unittest.TestCase):
    def setUp(self):
        self.depot = Depot("depot-1", "Central", Coordinates(30.0, 31.0))
        self.bins = [make_bin(i, fill=100.0, lat=30.0 + i * 0.01,
                              lon=31.0 + (i % 3) * 0.01) for i in range(1, 9)]

    def test_route_distance_positive(self):
        self.assertGreater(route_distance_km(self.depot.location, self.bins), 0)
        self.assertEqual(route_distance_km(self.depot.location, []), 0.0)

    def test_nearest_neighbour_visits_all(self):
        order = nearest_neighbour_order(self.depot.location, self.bins)
        self.assertEqual({b.bin_id for b in order}, {b.bin_id for b in self.bins})

    def test_two_opt_not_worse(self):
        order = list(reversed(self.bins))
        improved = two_opt(self.depot.location, order)
        self.assertLessEqual(route_distance_km(self.depot.location, improved),
                             route_distance_km(self.depot.location, order) + 1e-9)

    def test_split_by_capacity(self):
        groups = split_by_capacity(self.bins, capacity_kg=250.0)
        for group in groups:
            self.assertLessEqual(sum(b.fill_kg for b in group), 250.0)
        self.assertEqual(sum(len(g) for g in groups), 8)

    def test_split_max_stops(self):
        groups = split_by_capacity(self.bins, 100000.0, max_stops=3)
        self.assertTrue(all(len(g) <= 3 for g in groups))

    def test_plan_routes_covers_all(self):
        vehicles = [Vehicle("vehicle-1", capacity_kg=350.0),
                    Vehicle("vehicle-2", capacity_kg=350.0)]
        routes = plan_routes(self.depot, self.bins, vehicles)
        served = [bid for r in routes for bid in r.stop_bin_ids]
        self.assertEqual(sorted(served), sorted(b.bin_id for b in self.bins))
        self.assertTrue(all(r.load_kg <= 350.0 for r in routes))

    def test_plan_routes_empty(self):
        self.assertEqual(plan_routes(self.depot, [], [Vehicle("v-1")]), [])

    def test_first_fit_decreasing(self):
        packs = first_fit_decreasing([("a", 60), ("b", 50), ("c", 40)], 100)
        self.assertEqual(sorted(len(p) for p in packs), [1, 2])

    def test_greedy_assign(self):
        result = greedy_assign(self.bins, [Vehicle("vehicle-1", capacity_kg=500.0)])
        self.assertEqual(len(result["assignment"]["vehicle-1"]), 5)
        self.assertEqual(len(result["unassigned"]), 3)

    def test_balance_and_utilisation(self):
        self.assertEqual(load_balance_score([100, 100]), 1.0)
        self.assertLess(load_balance_score([10, 190]), 0.5)
        self.assertEqual(utilisation(50, 200), 0.25)
        self.assertEqual(estimate_trips(1001, 500), 3)
        self.assertEqual(estimate_trips(0, 500), 0)


if __name__ == "__main__":
    unittest.main()
