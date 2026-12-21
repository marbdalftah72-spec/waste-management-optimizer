"""Bin registry, fill simulation, overflow risk and prioritisation."""
from .exceptions import DuplicateError, NotFoundError
from .models import BinStatus, WasteType
from .utils import clamp, mean
from .validation import validate_bin


class BinManager:
    def __init__(self, config=None):
        self._bins = {}
        self.config = config

    def __len__(self):
        return len(self._bins)

    def __contains__(self, bin_id):
        return bin_id in self._bins

    def add(self, bin_obj, replace=False):
        validate_bin(bin_obj)
        if bin_obj.bin_id in self._bins and not replace:
            raise DuplicateError(f"bin already exists: {bin_obj.bin_id}")
        self._bins[bin_obj.bin_id] = bin_obj
        return bin_obj

    def get(self, bin_id):
        if bin_id not in self._bins:
            raise NotFoundError(f"bin not found: {bin_id}")
        return self._bins[bin_id]

    def remove(self, bin_id):
        if bin_id not in self._bins:
            raise NotFoundError(f"bin not found: {bin_id}")
        return self._bins.pop(bin_id)

    def all(self):
        return list(self._bins.values())

    def by_zone(self, zone):
        return [b for b in self._bins.values() if b.zone == zone]

    def by_type(self, waste_type):
        waste_type = WasteType(waste_type)
        return [b for b in self._bins.values() if b.waste_type == waste_type]

    def zones(self):
        return sorted({b.zone for b in self._bins.values()})

    def simulate_days(self, days):
        """Advance fill levels by daily rate; returns ids that became full."""
        became_full = []
        for b in self._bins.values():
            if b.status in (BinStatus.MAINTENANCE, BinStatus.OFFLINE):
                continue
            was_full = b.is_full
            b.add_waste(b.daily_fill_rate_kg * days)
            if b.is_full and not was_full:
                became_full.append(b.bin_id)
        return became_full

    def overflow_risk(self, bin_obj):
        """0..1 risk combining fill ratio and days-until-full pressure."""
        ratio = clamp(bin_obj.fill_ratio, 0.0, 1.0)
        days = bin_obj.days_until_full()
        if days == float("inf"):
            urgency = 0.0
        elif days < 1:
            urgency = 1.0
        else:
            urgency = clamp(1.0 - days / 7.0, 0.0, 1.0)
        return clamp(0.7 * ratio + 0.3 * urgency, 0.0, 1.0)

    def service_due(self, threshold=None):
        threshold = threshold if threshold is not None else (
            self.config.service_threshold_ratio if self.config else 0.70)
        due = [b for b in self._bins.values()
               if b.status in (BinStatus.ACTIVE, BinStatus.FULL) and b.fill_ratio >= threshold]
        return sorted(due, key=lambda b: self.overflow_risk(b), reverse=True)

    def prioritized(self, bins=None):
        pool = bins if bins is not None else self.all()
        return sorted(pool, key=lambda b: (self.overflow_risk(b), b.fill_kg), reverse=True)

    def total_fill_kg(self):
        return sum(b.fill_kg for b in self._bins.values())

    def total_capacity_kg(self):
        return sum(b.capacity_kg for b in self._bins.values())

    def average_fill_ratio(self):
        return mean([b.fill_ratio for b in self._bins.values()])

    def empty_bins(self, bin_ids):
        return {bid: self.get(bid).empty() for bid in bin_ids}
