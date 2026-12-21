"""Runtime configuration with sane defaults and dict round-tripping."""
from dataclasses import dataclass, asdict

from .exceptions import ConfigurationError


@dataclass
class OptimizerConfig:
    service_threshold_ratio: float = 0.70
    overflow_threshold_ratio: float = 0.90
    average_speed_kmh: float = 32.0
    stop_service_minutes: float = 4.0
    shift_start_hour: float = 6.0
    shift_end_hour: float = 18.0
    co2_kg_per_km_default: float = 0.85
    diversion_target_ratio: float = 0.55
    max_stops_per_route: int = 60

    def validate(self):
        if not (0 < self.service_threshold_ratio < self.overflow_threshold_ratio <= 1.0):
            raise ConfigurationError("thresholds must satisfy 0 < service < overflow <= 1")
        if self.average_speed_kmh <= 0:
            raise ConfigurationError("average_speed_kmh must be positive")
        if not (0 <= self.shift_start_hour < self.shift_end_hour <= 24):
            raise ConfigurationError("invalid shift hours")
        if self.max_stops_per_route < 1:
            raise ConfigurationError("max_stops_per_route must be >= 1")
        return True

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        known = {f for f in cls.__dataclass_fields__}
        cfg = cls(**{k: v for k, v in (data or {}).items() if k in known})
        cfg.validate()
        return cfg
