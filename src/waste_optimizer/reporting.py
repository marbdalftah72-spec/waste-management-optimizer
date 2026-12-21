"""Report rendering: text, Markdown, JSON and CSV."""
import csv
import io
import json


def summary_dict(bin_stats, route_stats, extra=None):
    data = {"bins": bin_stats, "routes": route_stats}
    if extra:
        data.update(extra)
    return data


def render_json(data):
    return json.dumps(data, indent=2, sort_keys=True)


def render_text(data):
    lines = ["Waste Management Optimizer Report", "=" * 36]
    for section, values in data.items():
        lines.append(f"\n[{section}]")
        if isinstance(values, dict):
            for key in sorted(values):
                lines.append(f"  {key}: {values[key]}")
        else:
            lines.append(f"  {values}")
    return "\n".join(lines) + "\n"


def render_markdown(data):
    lines = ["# Waste Management Optimizer Report", ""]
    for section, values in data.items():
        lines.append(f"## {section}")
        lines.append("")
        if isinstance(values, dict):
            lines.append("| Metric | Value |")
            lines.append("|---|---|")
            for key in sorted(values):
                lines.append(f"| {key} | {values[key]} |")
        else:
            lines.append(str(values))
        lines.append("")
    return "\n".join(lines)


def render_routes_csv(routes):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["route_id", "vehicle_id", "depot_id", "stops",
                     "distance_km", "load_kg", "duration_hours", "stop_bin_ids"])
    for route in routes:
        writer.writerow([route.route_id, route.vehicle_id, route.depot_id,
                         route.stop_count, route.distance_km, route.load_kg,
                         route.duration_hours, ";".join(route.stop_bin_ids)])
    return buffer.getvalue()


def render_bins_csv(bins):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["bin_id", "zone", "waste_type", "status", "capacity_kg",
                     "fill_kg", "fill_ratio", "latitude", "longitude"])
    for b in bins:
        writer.writerow([b.bin_id, b.zone, b.waste_type.value, b.status.value,
                         b.capacity_kg, b.fill_kg, round(b.fill_ratio, 3),
                         b.location.latitude, b.location.longitude])
    return buffer.getvalue()


def render(data, fmt="text", routes=None, bins=None):
    fmt = fmt.lower()
    if fmt == "json":
        return render_json(data)
    if fmt == "markdown":
        return render_markdown(data)
    if fmt == "csv":
        if routes is not None:
            return render_routes_csv(routes)
        if bins is not None:
            return render_bins_csv(bins)
        raise ValueError("csv format needs routes or bins")
    if fmt == "text":
        return render_text(data)
    raise ValueError(f"unknown report format: {fmt}")
