"""Collection scheduling: weekly plans, shifts and time windows."""
from .models import ScheduleEntry
from .validation import validate_time_window

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def in_window(hour, start, end):
    validate_time_window(start, end)
    return start <= hour <= end


def shift_length_hours(start, end):
    validate_time_window(start, end)
    return end - start


def build_weekly_schedule(routes, zones=None, config=None, days=None):
    """Spread routes across weekdays round-robin within shift hours."""
    days = days or WEEKDAYS[:5]
    start = config.shift_start_hour if config else 6.0
    entries = []
    cursor = {day: start for day in days}
    for i, route in enumerate(routes):
        day = days[i % len(days)]
        begin = cursor[day]
        end = begin + max(route.duration_hours, 0.25)
        zone = (zones or {}).get(route.route_id, "default")
        entries.append(ScheduleEntry(day=day, vehicle_id=route.vehicle_id,
                                     route_id=route.route_id, start_hour=round(begin, 2),
                                     end_hour=round(end, 2), zone=zone))
        cursor[day] = end
    return entries


def schedule_by_day(entries):
    grouped = {day: [] for day in WEEKDAYS}
    for entry in entries:
        grouped.setdefault(entry.day, []).append(entry)
    return {day: items for day, items in grouped.items() if items}


def detect_conflicts(entries):
    """Same vehicle overlapping entries on the same day."""
    conflicts = []
    ordered = sorted(entries, key=lambda e: (e.day, e.vehicle_id, e.start_hour))
    for a, b in zip(ordered, ordered[1:]):
        if a.day == b.day and a.vehicle_id == b.vehicle_id and b.start_hour < a.end_hour:
            conflicts.append((a.route_id, b.route_id))
    return conflicts


def collection_frequency(days_until_full):
    """Recommended collections per week given fill speed."""
    if days_until_full == float("inf") or days_until_full > 7:
        return 1
    if days_until_full > 3.5:
        return 2
    if days_until_full > 2:
        return 3
    return 7
