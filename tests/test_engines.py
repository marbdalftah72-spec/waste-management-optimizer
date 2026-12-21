import unittest

from waste_optimizer import analytics, emissions, forecasting, reporting, scheduling
from waste_optimizer.models import Coordinates, Route, Vehicle, WasteBin, WasteType


def make_bin(i, fill, waste_type=WasteType.GENERAL, zone="north"):
    return WasteBin(bin_id=f"bin-{i}", location=Coordinates(30.0, 31.0),
                    capacity_kg=200.0, fill_kg=fill, waste_type=waste_type, zone=zone)


class TestForecasting(unittest.TestCase):
    def test_moving_average(self):
        self.assertEqual(forecasting.moving_average([1, 2, 3, 4], 2), [1.5, 2.5, 3.5])

    def test_linear_regression(self):
        slope, intercept = forecasting.linear_regression([1, 3, 5, 7])
        self.assertAlmostEqual(slope, 2.0)
        self.assertAlmostEqual(intercept, 1.0)

    def test_forecast_linear(self):
        self.assertEqual(forecasting.forecast_linear([1, 3, 5], 2), [7.0, 9.0])

    def test_exponential_smoothing(self):
        smoothed = forecasting.exponential_smoothing([10, 20], alpha=0.5)
        self.assertEqual(smoothed, [10.0, 15.0])
        with self.assertRaises(ValueError):
            forecasting.exponential_smoothing([1], alpha=0)

    def test_forecast_exponential_flat(self):
        self.assertEqual(len(forecasting.forecast_exponential([5, 6, 7], 4)), 4)

    def test_seasonal_indices(self):
        indices = forecasting.seasonal_indices([10, 20] * 4, period=2)
        self.assertAlmostEqual(indices[0], 2 / 3, places=5)
        self.assertAlmostEqual(indices[1], 4 / 3, places=5)

    def test_forecast_seasonal_length(self):
        self.assertEqual(len(forecasting.forecast_seasonal(list(range(21)), 7)), 7)


class TestScheduling(unittest.TestCase):
    def test_in_window(self):
        self.assertTrue(scheduling.in_window(9, 6, 18))
        self.assertFalse(scheduling.in_window(20, 6, 18))

    def test_weekly_schedule_and_grouping(self):
        routes = [Route(f"route-{i}", "vehicle-1", "depot-1", ["bin-1"],
                        duration_hours=2.0) for i in range(1, 4)]
        entries = scheduling.build_weekly_schedule(routes)
        self.assertEqual(len(entries), 3)
        self.assertEqual(entries[0].day, "monday")
        self.assertTrue(scheduling.schedule_by_day(entries))

    def test_detect_conflicts(self):
        from waste_optimizer.models import ScheduleEntry
        entries = [ScheduleEntry("monday", "vehicle-1", "route-1", 6, 10),
                   ScheduleEntry("monday", "vehicle-1", "route-2", 9, 12)]
        self.assertEqual(scheduling.detect_conflicts(entries),
                         [("route-1", "route-2")])

    def test_collection_frequency(self):
        self.assertEqual(scheduling.collection_frequency(10), 1)
        self.assertEqual(scheduling.collection_frequency(1), 7)
        self.assertEqual(scheduling.collection_frequency(float("inf")), 1)


class TestEmissionsAnalyticsReporting(unittest.TestCase):
    def setUp(self):
        self.bins = [make_bin(1, 100.0), make_bin(2, 100.0, WasteType.RECYCLABLE),
                     make_bin(3, 190.0, WasteType.ORGANIC, zone="south")]
        self.route = Route("route-1", "vehicle-1", "depot-1",
                           ["bin-1", "bin-2"], distance_km=50.0, load_kg=200.0,
                           duration_hours=2.0)
        self.vehicle = Vehicle("vehicle-1", capacity_kg=1000.0, co2_kg_per_km=0.8)

    def test_route_co2_and_fuel(self):
        self.assertEqual(emissions.route_co2_kg(self.route, self.vehicle), 40.0)
        self.assertEqual(emissions.fuel_litres(self.route, self.vehicle), 14.0)

    def test_diversion_savings(self):
        savings = emissions.diversion_savings_kg({"recyclable": 100.0, "general": 500.0})
        self.assertEqual(savings, 110.0)

    def test_net_emissions(self):
        net = emissions.net_emissions_kg([self.route], {"vehicle-1": self.vehicle},
                                         {"recyclable": 100.0})
        self.assertEqual(net, -70.0)

    def test_co2_per_tonne(self):
        self.assertEqual(emissions.co2_per_tonne(40.0, 200.0), 200.0)
        self.assertEqual(emissions.co2_per_tonne(40.0, 0), 0.0)

    def test_fill_statistics(self):
        stats = analytics.fill_statistics(self.bins)
        self.assertEqual(stats["bin_count"], 3)
        self.assertEqual(stats["full_bins"], 1)
        self.assertEqual(stats["total_fill_kg"], 390.0)

    def test_diversion_rate(self):
        self.assertAlmostEqual(analytics.diversion_rate(self.bins), 0.74, places=2)

    def test_route_statistics_and_utilisation(self):
        stats = analytics.route_statistics([self.route])
        self.assertEqual(stats["total_stops"], 2)
        util = analytics.vehicle_utilisation([self.route], [self.vehicle])
        self.assertEqual(util["vehicle-1"], 0.2)

    def test_reporting_formats(self):
        data = {"bins": analytics.fill_statistics(self.bins)}
        self.assertIn("bin_count", reporting.render(data, "text"))
        self.assertIn("| bin_count | 3 |", reporting.render(data, "markdown"))
        self.assertIn('"bin_count": 3', reporting.render(data, "json"))
        csv_text = reporting.render(data, "csv", routes=[self.route])
        self.assertIn("route-1", csv_text)
        self.assertIn("bin-1", reporting.render_bins_csv(self.bins))
        with self.assertRaises(ValueError):
            reporting.render(data, "yaml")


if __name__ == "__main__":
    unittest.main()
