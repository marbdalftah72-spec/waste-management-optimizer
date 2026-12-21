"""Fleet registry, availability and maintenance handling."""
from .exceptions import DuplicateError, NotFoundError
from .models import VehicleType
from .validation import validate_vehicle


class FleetManager:
    def __init__(self):
        self._vehicles = {}
        self._maintenance = {}  # vehicle_id -> set of day names

    def __len__(self):
        return len(self._vehicles)

    def add(self, vehicle, replace=False):
        validate_vehicle(vehicle)
        if vehicle.vehicle_id in self._vehicles and not replace:
            raise DuplicateError(f"vehicle already exists: {vehicle.vehicle_id}")
        self._vehicles[vehicle.vehicle_id] = vehicle
        return vehicle

    def get(self, vehicle_id):
        if vehicle_id not in self._vehicles:
            raise NotFoundError(f"vehicle not found: {vehicle_id}")
        return self._vehicles[vehicle_id]

    def remove(self, vehicle_id):
        if vehicle_id not in self._vehicles:
            raise NotFoundError(f"vehicle not found: {vehicle_id}")
        self._maintenance.pop(vehicle_id, None)
        return self._vehicles.pop(vehicle_id)

    def all(self):
        return list(self._vehicles.values())

    def available(self, day=None):
        result = []
        for v in self._vehicles.values():
            if not v.available:
                continue
            if day and day in self._maintenance.get(v.vehicle_id, set()):
                continue
            result.append(v)
        return result

    def by_type(self, vehicle_type):
        vehicle_type = VehicleType(vehicle_type)
        return [v for v in self._vehicles.values() if v.vehicle_type == vehicle_type]

    def schedule_maintenance(self, vehicle_id, day):
        self.get(vehicle_id)
        self._maintenance.setdefault(vehicle_id, set()).add(day)

    def maintenance_days(self, vehicle_id):
        return sorted(self._maintenance.get(vehicle_id, set()))

    def total_capacity_kg(self, day=None):
        return sum(v.capacity_kg for v in self.available(day))

    def smallest_sufficient(self, load_kg, day=None):
        candidates = [v for v in self.available(day) if v.capacity_kg >= load_kg]
        return min(candidates, key=lambda v: v.capacity_kg) if candidates else None

    def set_available(self, vehicle_id, available):
        vehicle = self.get(vehicle_id)
        vehicle.available = bool(available)
        return vehicle
