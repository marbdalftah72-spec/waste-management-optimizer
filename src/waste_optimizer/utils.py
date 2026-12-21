"""Small shared utilities: maths, ids, formatting, statistics helpers."""
import math
import statistics


def clamp(value, low, high):
    return max(low, min(high, value))


def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in kilometres between two lat/lon points."""
    radius = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(a)))


def euclidean(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def median(values):
    values = list(values)
    return statistics.median(values) if values else 0.0


def percentile(values, pct):
    """Nearest-rank percentile; pct in [0, 100]."""
    values = sorted(values)
    if not values:
        return 0.0
    if pct <= 0:
        return float(values[0])
    if pct >= 100:
        return float(values[-1])
    rank = math.ceil(pct / 100.0 * len(values))
    return float(values[max(0, rank - 1)])


def stddev(values):
    values = list(values)
    return statistics.pstdev(values) if len(values) > 1 else 0.0


def safe_div(numerator, denominator, default=0.0):
    return numerator / denominator if denominator else default


def round2(value):
    return round(float(value), 2)


def format_kg(value):
    if abs(value) >= 1000:
        return f"{value / 1000:.2f} t"
    return f"{value:.1f} kg"


def format_km(value):
    return f"{value:.2f} km"


def chunked(seq, size):
    seq = list(seq)
    if size <= 0:
        raise ValueError("chunk size must be positive")
    return [seq[i:i + size] for i in range(0, len(seq), size)]


def slugify(text):
    out = []
    for ch in str(text).strip().lower():
        out.append(ch if ch.isalnum() else "-")
    slug = "".join(out).strip("-")
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug or "item"
