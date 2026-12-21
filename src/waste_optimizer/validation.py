"""Input validation with structured, field-tagged errors."""
import re

from .exceptions import ValidationError
from .models import WasteType, VehicleType

_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_\-]{0,63}$")


def validate_id(value, field="id"):
    if not isinstance(value, str) or not _ID_RE.match(value):
        raise ValidationError(f"invalid {field}: {value!r}", field=field)
    return value


def validate_coordinates(latitude, longitude):
    if not (-90.0 <= float(latitude) <= 90.0):
        raise ValidationError("latitude out of range [-90, 90]", field="latitude")
    if not (-180.0 <= float(longitude) <= 180.0):
        raise ValidationError("longitude out of range [-180, 180]", field="longitude")
    return True


def validate_positive(value, field):
    if float(value) <= 0:
        raise ValidationError(f"{field} must be positive", field=field)
    return float(value)


def validate_non_negative(value, field):
    if float(value) < 0:
        raise ValidationError(f"{field} must be non-negative", field=field)
    return float(value)


def validate_fill(fill_kg, capacity_kg):
    validate_non_negative(fill_kg, "fill_kg")
    validate_positive(capacity_kg, "capacity_kg")
    if fill_kg > capacity_kg * 1.5:
        raise ValidationError("fill_kg exceeds 150% of capacity", field="fill_kg")
    return True


def validate_waste_type(value):
    try:
        return WasteType(value)
    except ValueError:
        raise ValidationError(f"unknown waste type: {value!r}", field="waste_type")


def validate_vehicle_type(value):
    try:
        return VehicleType(value)
    except ValueError:
        raise ValidationError(f"unknown vehicle type: {value!r}", field="vehicle_type")


def validate_time_window(start_hour, end_hour):
    if not (0.0 <= start_hour < end_hour <= 24.0):
        raise ValidationError("invalid time window", field="window")
    return True


def validate_priority(priority):
    if not (1 <= int(priority) <= 10):
        raise ValidationError("priority must be 1..10", field="priority")
    return int(priority)


def validate_bin(bin_obj):
    validate_id(bin_obj.bin_id, "bin_id")
    validate_coordinates(bin_obj.location.latitude, bin_obj.location.longitude)
    validate_fill(bin_obj.fill_kg, bin_obj.capacity_kg)
    validate_non_negative(bin_obj.daily_fill_rate_kg, "daily_fill_rate_kg")
    return True


def validate_vehicle(vehicle):
    validate_id(vehicle.vehicle_id, "vehicle_id")
    validate_positive(vehicle.capacity_kg, "capacity_kg")
    validate_positive(vehicle.max_route_km, "max_route_km")
    validate_non_negative(vehicle.co2_kg_per_km, "co2_kg_per_km")
    if vehicle.crew_size < 1:
        raise ValidationError("crew_size must be >= 1", field="crew_size")
    return True


def collect_errors(checks):
    """Run callables, returning list of error strings (empty when all pass)."""
    errors = []
    for check in checks:
        try:
            check()
        except ValidationError as exc:
            errors.append(str(exc))
    return errors
