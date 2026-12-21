"""Demand forecasting: moving average, regression, smoothing, seasonality."""
from .utils import mean


def moving_average(series, window=3):
    if window <= 0:
        raise ValueError("window must be positive")
    series = list(series)
    if len(series) < window:
        return [mean(series)] if series else []
    return [mean(series[i:i + window]) for i in range(len(series) - window + 1)]


def linear_regression(series):
    """Return (slope, intercept) for y over x=0..n-1."""
    series = list(series)
    n = len(series)
    if n == 0:
        return (0.0, 0.0)
    if n == 1:
        return (0.0, float(series[0]))
    xs = list(range(n))
    mx, my = mean(xs), mean(series)
    denom = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, series)) / denom if denom else 0.0
    return (slope, my - slope * mx)


def forecast_linear(series, horizon):
    slope, intercept = linear_regression(series)
    start = len(series)
    return [max(0.0, intercept + slope * (start + i)) for i in range(horizon)]


def exponential_smoothing(series, alpha=0.3):
    if not (0 < alpha <= 1):
        raise ValueError("alpha must be in (0, 1]")
    series = list(series)
    if not series:
        return []
    smoothed = [float(series[0])]
    for value in series[1:]:
        smoothed.append(alpha * value + (1 - alpha) * smoothed[-1])
    return smoothed


def forecast_exponential(series, horizon, alpha=0.3):
    smoothed = exponential_smoothing(series, alpha)
    if not smoothed:
        return [0.0] * horizon
    return [smoothed[-1]] * horizon


def seasonal_indices(series, period=7):
    """Average ratio per position in the period; 1.0 means average."""
    series = list(series)
    if not series or period <= 0:
        return [1.0] * max(period, 0)
    overall = mean(series) or 1.0
    indices = []
    for pos in range(period):
        bucket = [series[i] for i in range(pos, len(series), period)]
        indices.append(mean(bucket) / overall if bucket else 1.0)
    return indices


def forecast_seasonal(series, horizon, period=7):
    base = forecast_linear(series, horizon)
    indices = seasonal_indices(series, period)
    start = len(series)
    return [value * indices[(start + i) % period] for i, value in enumerate(base)]


def forecast_fill_days(bin_obj):
    return bin_obj.days_until_full()
