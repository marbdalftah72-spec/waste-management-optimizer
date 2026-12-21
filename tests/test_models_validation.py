import unittest

from waste_optimizer.config import OptimizerConfig
from waste_optimizer.exceptions import ConfigurationError, ValidationError
from waste_optimizer.models import (BinStatus, Coordinates, Vehicle, WasteBin,
                                    WasteType)
from waste_optimizer.utils import (chunked, clamp, haversine_km, mean,
                                   percentile, safe_div, slugify)
from waste_optimizer.validation import (collect_errors, validate_bin,
                                        validate_coordinates, validate_id,
                                        validate_priority, validate_time_window,
                                        validate_vehicle, validate_waste_type)


def make_bin(**kw):
    defaults = dict(bin_id="bin-1", location=Coordinates(30.0, 31.0),
                    capacity_kg=200.0, fill_kg=100.0)
    defaults.update(kw)
    return WasteBin(**defaults)


class TestModels(unittest.TestCase):
    def test_fill_ratio(self):
        self.assertEqual(make_bin().fill_ratio, 0.5)

    def test_remaining(self):
        self.assertEqual(make_bin().remaining_kg, 100.0)

    def test_is_full(self):
        self.assertTrue(make_bin(fill_kg=195.0).is_full)
        self.assertFalse(make_bin().is_full)

    def test_days_until_full(self):
        self.assertEqual(make_bin(daily_fill_rate_kg=25.0).days_until_full(), 4.0)

    def test_days_until_full_zero_rate(self):
        self.assertEqual(make_bin(daily_fill_rate_kg=0).days_until_full(), float("inf"))

    def test_add_waste_marks_full(self):
        b = make_bin()
        b.add_waste(95.0)
        self.assertEqual(b.status, BinStatus.FULL)

    def test_empty_returns_collected(self):
        b = make_bin(fill_kg=80.0)
        self.assertEqual(b.empty(), 80.0)
        self.assertEqual(b.fill_kg, 0.0)

    def test_bin_dict_roundtrip(self):
        b = make_bin(waste_type=WasteType.GLASS, zone="east")
        clone = WasteBin.from_dict(b.to_dict())
        self.assertEqual(clone.waste_type, WasteType.GLASS)
        self.assertEqual(clone.zone, "east")
        self.assertEqual(clone.location.latitude, 30.0)

    def test_vehicle_can_carry(self):
        v = Vehicle("vehicle-1", capacity_kg=1000.0)
        self.assertTrue(v.can_carry(500.0))
        self.assertFalse(v.can_carry(1500.0))
        v.available = False
        self.assertFalse(v.can_carry(10.0))

    def test_vehicle_dict_roundtrip(self):
        v = Vehicle.from_dict(Vehicle("vehicle-2").to_dict())
        self.assertEqual(v.vehicle_id, "vehicle-2")

    def test_coordinate_distance_zero(self):
        c = Coordinates(30.0, 31.0)
        self.assertEqual(c.distance_km(c), 0.0)

    def test_haversine_known(self):
        # ~111 km per degree of latitude
        self.assertAlmostEqual(haversine_km(0, 0, 1, 0), 111.19, delta=1.0)


class TestValidation(unittest.TestCase):
    def test_valid_id(self):
        self.assertEqual(validate_id("bin-01_A"), "bin-01_A")

    def test_invalid_id(self):
        with self.assertRaises(ValidationError):
            validate_id("bad id!")

    def test_coordinates_range(self):
        self.assertTrue(validate_coordinates(90, 180))
        with self.assertRaises(ValidationError):
            validate_coordinates(91, 0)
        with self.assertRaises(ValidationError):
            validate_coordinates(0, 181)

    def test_waste_type(self):
        self.assertEqual(validate_waste_type("organic"), WasteType.ORGANIC)
        with self.assertRaises(ValidationError):
            validate_waste_type("unknown")

    def test_time_window(self):
        self.assertTrue(validate_time_window(6, 18))
        with self.assertRaises(ValidationError):
            validate_time_window(18, 6)

    def test_priority(self):
        self.assertEqual(validate_priority(1), 1)
        with self.assertRaises(ValidationError):
            validate_priority(11)

    def test_validate_bin_and_vehicle(self):
        self.assertTrue(validate_bin(make_bin()))
        self.assertTrue(validate_vehicle(Vehicle("vehicle-1")))
        with self.assertRaises(ValidationError):
            validate_bin(make_bin(capacity_kg=-1))

    def test_collect_errors(self):
        errors = collect_errors([lambda: validate_id("ok-1"),
                                 lambda: validate_id("bad id")])
        self.assertEqual(len(errors), 1)


class TestConfigUtils(unittest.TestCase):
    def test_config_defaults_valid(self):
        self.assertTrue(OptimizerConfig().validate())

    def test_config_invalid_thresholds(self):
        with self.assertRaises(ConfigurationError):
            OptimizerConfig(service_threshold_ratio=0.95).validate()

    def test_config_roundtrip(self):
        cfg = OptimizerConfig.from_dict(OptimizerConfig().to_dict())
        self.assertEqual(cfg.max_stops_per_route, 60)

    def test_utils(self):
        self.assertEqual(clamp(5, 0, 3), 3)
        self.assertEqual(mean([2, 4]), 3)
        self.assertEqual(mean([]), 0.0)
        self.assertEqual(safe_div(1, 0), 0.0)
        self.assertEqual(percentile([1, 2, 3, 4], 50), 2)
        self.assertEqual(chunked([1, 2, 3], 2), [[1, 2], [3]])
        self.assertEqual(slugify("North Zone!"), "north-zone")


if __name__ == "__main__":
    unittest.main()
