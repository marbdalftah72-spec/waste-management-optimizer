"""Deterministic demo-data generation (no randomness without a seed)."""
import random

from .models import Coordinates, Depot, Vehicle, VehicleType, WasteBin, WasteType

ZONES = ["north", "south", "east", "west", "central"]
WASTE_TYPES = list(WasteType)


def generate_bins(count=24, seed=42, centre=(30.0444, 31.2357)):
    rng = random.Random(seed)
    bins = []
    for i in range(count):
        capacity = rng.choice([120.0, 240.0, 360.0, 660.0])
        bins.append(WasteBin(
            bin_id=f"bin-{i + 1:03d}",
            location=Coordinates(centre[0] + rng.uniform(-0.08, 0.08),
                                 centre[1] + rng.uniform(-0.08, 0.08)),
            capacity_kg=capacity,
            fill_kg=round(capacity * rng.uniform(0.15, 0.98), 1),
            waste_type=WASTE_TYPES[i % len(WASTE_TYPES)],
            zone=ZONES[i % len(ZONES)],
            daily_fill_rate_kg=round(rng.uniform(4.0, 30.0), 1),
        ))
    return bins


def generate_vehicles(count=4):
    types = [VehicleType.COMPACTOR, VehicleType.SIDE_LOADER,
             VehicleType.ELECTRIC, VehicleType.REAR_LOADER]
    vehicles = []
    for i in range(count):
        vtype = types[i % len(types)]
        vehicles.append(Vehicle(
            vehicle_id=f"vehicle-{i + 1}",
            capacity_kg=5000.0 if vtype != VehicleType.ELECTRIC else 3500.0,
            vehicle_type=vtype,
            co2_kg_per_km=0.12 if vtype == VehicleType.ELECTRIC else 0.85,
            fuel_litres_per_100km=0.0 if vtype == VehicleType.ELECTRIC else 28.0,
        ))
    return vehicles


def default_depot():
    return Depot("depot-1", "Central Depot", Coordinates(30.0444, 31.2357))


def historical_series(days=30, seed=7, base=1200.0):
    rng = random.Random(seed)
    return [round(base + 8 * day + rng.uniform(-90, 90) + (140 if day % 7 in (5, 6) else 0), 1)
            for day in range(days)]
