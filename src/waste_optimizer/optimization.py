"""Load optimisation: bin packing, greedy assignment, load balancing."""
from .utils import mean, stddev


def first_fit_decreasing(items, capacity):
    """Pack (id, weight) items into bins of given capacity. Returns list of lists."""
    ordered = sorted(items, key=lambda kv: kv[1], reverse=True)
    packs = []  # [remaining, [ids]]
    for item_id, weight in ordered:
        placed = False
        for pack in packs:
            if weight <= pack[0]:
                pack[0] -= weight
                pack[1].append(item_id)
                placed = True
                break
        if not placed:
            packs.append([capacity - weight, [item_id]])
    return [ids for _remaining, ids in packs]


def greedy_assign(bins, vehicles):
    """Assign heaviest bins first to the vehicle with most remaining capacity."""
    remaining = {v.vehicle_id: v.capacity_kg for v in vehicles}
    assignment = {v.vehicle_id: [] for v in vehicles}
    unassigned = []
    for b in sorted(bins, key=lambda x: x.fill_kg, reverse=True):
        candidates = [vid for vid, cap in remaining.items() if cap >= b.fill_kg]
        if not candidates:
            unassigned.append(b.bin_id)
            continue
        chosen = max(candidates, key=lambda vid: remaining[vid])
        assignment[chosen].append(b.bin_id)
        remaining[chosen] -= b.fill_kg
    return {"assignment": assignment, "unassigned": unassigned,
            "remaining_kg": remaining}


def load_balance_score(loads):
    """1.0 = perfectly balanced, lower = more skewed. Empty -> 1.0."""
    loads = list(loads)
    if not loads or mean(loads) == 0:
        return 1.0
    coefficient = stddev(loads) / mean(loads)
    return max(0.0, 1.0 - coefficient)


def utilisation(load_kg, capacity_kg):
    return load_kg / capacity_kg if capacity_kg else 0.0


def estimate_trips(total_kg, vehicle_capacity_kg):
    if vehicle_capacity_kg <= 0:
        raise ValueError("capacity must be positive")
    trips = int(total_kg // vehicle_capacity_kg)
    return trips + (1 if total_kg % vehicle_capacity_kg else 0) if total_kg else 0
