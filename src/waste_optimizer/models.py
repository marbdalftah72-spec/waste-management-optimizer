"""Domain models: bins, vehicles, depots, tasks, routes and schedules."""
from dataclasses import dataclass, field, asdict
from enum import Enum

from .utils import haversine_km, clamp


class WasteType(str, Enum):
    GENERAL = "general"
    RECYCLABLE = "recyclable"
    ORGANIC = "organic"
    GLASS = "glass"
    HAZARDOUS = "hazardous"
    ELECTRONIC = "electronic"


class BinStatus(str, Enum):
    ACTIVE = "active"
    FULL = "full"
    MAINTENANCE = "maintenance"
    OFFLINE = "offline"


class VehicleType(str, Enum):
    COMPACTOR = "compactor"
    SIDE_LOADER = "side_loader"
    REAR_LOADER = "rear_loader"
    ELECTRIC = "electric"
    SMALL = "small"


class TaskStatus(str, Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    COMPLETED = "completed"
    SKIPPED = "skipped"


@dataclass
class Coordinates:
    latitude: float
    longitude: float

    def distance_km(self, other):
        return haversine_km(self.latitude, self.longitude, other.latitude, other.longitude)

    def to_dict(self):
        return {"latitude": self.latitude, "longitude": self.longitude}

    @classmethod
    def from_dict(cls, data):
        return cls(float(data["latitude"]), float(data["longitude"]))


@dataclass
class WasteBin:
    bin_id: str
    location: Coordinates
    capacity_kg: float = 240.0
    fill_kg: float = 0.0
    waste_type: WasteType = WasteType.GENERAL
    status: BinStatus = BinStatus.ACTIVE
    zone: str = "default"
    daily_fill_rate_kg: float = 10.0

    @property
    def fill_ratio(self):
        return clamp(self.fill_kg / self.capacity_kg, 0.0, 1.5) if self.capacity_kg else 0.0

    @property
    def remaining_kg(self):
        return max(0.0, self.capacity_kg - self.fill_kg)

    @property
    def is_full(self):
        return self.fill_ratio >= 0.95 or self.status == BinStatus.FULL

    def days_until_full(self):
        if self.daily_fill_rate_kg <= 0:
            return float("inf")
        return self.remaining_kg / self.daily_fill_rate_kg

    def add_waste(self, kg):
        self.fill_kg = max(0.0, self.fill_kg + kg)
        if self.fill_ratio >= 0.95:
            self.status = BinStatus.FULL
        return self.fill_kg

    def empty(self):
        collected = self.fill_kg
        self.fill_kg = 0.0
        if self.status == BinStatus.FULL:
            self.status = BinStatus.ACTIVE
        return collected

    def to_dict(self):
        data = asdict(self)
        data["waste_type"] = self.waste_type.value
        data["status"] = self.status.value
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            bin_id=data["bin_id"],
            location=Coordinates.from_dict(data["location"]),
            capacity_kg=float(data.get("capacity_kg", 240.0)),
            fill_kg=float(data.get("fill_kg", 0.0)),
            waste_type=WasteType(data.get("waste_type", "general")),
            status=BinStatus(data.get("status", "active")),
            zone=data.get("zone", "default"),
            daily_fill_rate_kg=float(data.get("daily_fill_rate_kg", 10.0)),
        )


@dataclass
class Vehicle:
    vehicle_id: str
    capacity_kg: float = 5000.0
    vehicle_type: VehicleType = VehicleType.COMPACTOR
    available: bool = True
    fuel_litres_per_100km: float = 28.0
    co2_kg_per_km: float = 0.85
    max_route_km: float = 180.0
    crew_size: int = 2
    depot_id: str = "depot-1"

    def can_carry(self, kg):
        return self.available and kg <= self.capacity_kg

    def to_dict(self):
        data = asdict(self)
        data["vehicle_type"] = self.vehicle_type.value
        return data

    @classmethod
    def from_dict(cls, data):
        data = dict(data)
        data["vehicle_type"] = VehicleType(data.get("vehicle_type", "compactor"))
        return cls(**data)


@dataclass
class Depot:
    depot_id: str
    name: str
    location: Coordinates

    def to_dict(self):
        return {"depot_id": self.depot_id, "name": self.name, "location": self.location.to_dict()}

    @classmethod
    def from_dict(cls, data):
        return cls(data["depot_id"], data["name"], Coordinates.from_dict(data["location"]))


@dataclass
class CollectionTask:
    task_id: str
    bin_id: str
    priority: int = 5  # 1 highest .. 10 lowest
    status: TaskStatus = TaskStatus.PENDING
    window_start_hour: float = 6.0
    window_end_hour: float = 18.0
    estimated_kg: float = 0.0

    def to_dict(self):
        data = asdict(self)
        data["status"] = self.status.value
        return data


@dataclass
class Route:
    route_id: str
    vehicle_id: str
    depot_id: str
    stop_bin_ids: list = field(default_factory=list)
    distance_km: float = 0.0
    load_kg: float = 0.0
    duration_hours: float = 0.0

    @property
    def stop_count(self):
        return len(self.stop_bin_ids)

    def to_dict(self):
        return asdict(self)


@dataclass
class ScheduleEntry:
    day: str
    vehicle_id: str
    route_id: str
    start_hour: float
    end_hour: float
    zone: str = "default"

    def to_dict(self):
        return asdict(self)
