"""Operational analytics over bins, routes and collections."""
from collections import Counter, defaultdict

from .models import WasteType
from .utils import mean, median, percentile, round2, safe_div


def fill_statistics(bins):
    ratios = [b.fill_ratio for b in bins]
    return {
        "bin_count": len(bins),
        "mean_fill_ratio": round2(mean(ratios)),
        "median_fill_ratio": round2(median(ratios)),
        "p90_fill_ratio": round2(percentile(ratios, 90)),
        "full_bins": sum(1 for b in bins if b.is_full),
        "total_fill_kg": round2(sum(b.fill_kg for b in bins)),
        "total_capacity_kg": round2(sum(b.capacity_kg for b in bins)),
    }


def fill_by_zone(bins):
    grouped = defaultdict(list)
    for b in bins:
        grouped[b.zone].append(b)
    return {zone: fill_statistics(items) for zone, items in sorted(grouped.items())}


def fill_by_type(bins):
    grouped = defaultdict(float)
    for b in bins:
        grouped[b.waste_type.value] += b.fill_kg
    return {k: round2(v) for k, v in sorted(grouped.items())}


def diversion_rate(bins):
    """Share of current fill that is not general waste."""
    total = sum(b.fill_kg for b in bins)
    diverted = sum(b.fill_kg for b in bins if b.waste_type != WasteType.GENERAL)
    return round2(safe_div(diverted, total))


def route_statistics(routes):
    return {
        "route_count": len(routes),
        "total_distance_km": round2(sum(r.distance_km for r in routes)),
        "total_load_kg": round2(sum(r.load_kg for r in routes)),
        "total_stops": sum(r.stop_count for r in routes),
        "mean_stops_per_route": round2(mean([r.stop_count for r in routes])),
        "mean_distance_km": round2(mean([r.distance_km for r in routes])),
        "total_duration_hours": round2(sum(r.duration_hours for r in routes)),
    }


def vehicle_utilisation(routes, vehicles):
    loads = Counter()
    for route in routes:
        loads[route.vehicle_id] += route.load_kg
    result = {}
    for vehicle in vehicles:
        result[vehicle.vehicle_id] = round2(
            safe_div(loads.get(vehicle.vehicle_id, 0.0), vehicle.capacity_kg))
    return result


def zone_counts(bins):
    return dict(sorted(Counter(b.zone for b in bins).items()))
