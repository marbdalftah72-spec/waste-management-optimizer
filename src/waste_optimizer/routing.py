"""Route construction and improvement: nearest neighbour + 2-opt."""
from .models import Route
from .utils import round2


def route_distance_km(depot_location, bins_in_order):
    """Depot -> stops -> depot distance."""
    if not bins_in_order:
        return 0.0
    total = depot_location.distance_km(bins_in_order[0].location)
    for a, b in zip(bins_in_order, bins_in_order[1:]):
        total += a.location.distance_km(b.location)
    total += bins_in_order[-1].location.distance_km(depot_location)
    return total


def nearest_neighbour_order(depot_location, bins):
    remaining = list(bins)
    order = []
    current = depot_location
    while remaining:
        nxt = min(remaining, key=lambda b: current.distance_km(b.location))
        order.append(nxt)
        remaining.remove(nxt)
        current = nxt.location
    return order


def two_opt(depot_location, bins_in_order, max_passes=50):
    """Improve an ordering by reversing segments while it shortens distance."""
    best = list(bins_in_order)
    if len(best) < 3:
        return best
    best_distance = route_distance_km(depot_location, best)
    for _ in range(max_passes):
        improved = False
        for i in range(len(best) - 1):
            for j in range(i + 2, len(best) + (1 if i == 0 else 0)):
                if j >= len(best):
                    candidate = best[:i] + list(reversed(best[i:]))
                else:
                    candidate = best[:i] + list(reversed(best[i:j])) + best[j:]
                dist = route_distance_km(depot_location, candidate)
                if dist + 1e-9 < best_distance:
                    best, best_distance, improved = candidate, dist, True
        if not improved:
            break
    return best


def split_by_capacity(ordered_bins, capacity_kg, max_stops=None):
    """Greedy split of an ordered stop list into capacity-feasible groups."""
    groups, current, load = [], [], 0.0
    for b in ordered_bins:
        over_capacity = current and load + b.fill_kg > capacity_kg
        over_stops = max_stops is not None and len(current) >= max_stops
        if over_capacity or over_stops:
            groups.append(current)
            current, load = [], 0.0
        current.append(b)
        load += b.fill_kg
    if current:
        groups.append(current)
    return groups


def build_route(route_id, vehicle, depot, bins_in_order, config=None):
    speed = config.average_speed_kmh if config else 32.0
    service_min = config.stop_service_minutes if config else 4.0
    distance = route_distance_km(depot.location, bins_in_order)
    duration = distance / speed + len(bins_in_order) * service_min / 60.0
    return Route(
        route_id=route_id,
        vehicle_id=vehicle.vehicle_id,
        depot_id=depot.depot_id,
        stop_bin_ids=[b.bin_id for b in bins_in_order],
        distance_km=round2(distance),
        load_kg=round2(sum(b.fill_kg for b in bins_in_order)),
        duration_hours=round2(duration),
    )


def plan_routes(depot, bins, vehicles, config=None):
    """Assign bins to vehicles: NN order, capacity split, 2-opt per route."""
    if not bins or not vehicles:
        return []
    ordered = nearest_neighbour_order(depot.location, bins)
    max_stops = config.max_stops_per_route if config else None
    routes = []
    pending = list(ordered)
    index = 0
    vehicle_cycle = list(vehicles)
    while pending:
        vehicle = vehicle_cycle[index % len(vehicle_cycle)]
        groups = split_by_capacity(pending, vehicle.capacity_kg, max_stops)
        group = groups[0]
        group = two_opt(depot.location, group)
        routes.append(build_route(f"route-{len(routes) + 1}", vehicle, depot, group, config))
        served = {b.bin_id for b in group}
        pending = [b for b in pending if b.bin_id not in served]
        index += 1
        if index > 10000:  # safety guard, never expected
            break
    return routes
