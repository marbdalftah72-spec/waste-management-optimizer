"""Waste Management Optimizer — routing, scheduling, forecasting, analytics."""
from .api import WasteOptimizerAPI
from .config import OptimizerConfig
from .models import (BinStatus, Coordinates, Depot, Route, Vehicle,
                     VehicleType, WasteBin, WasteType)

__version__ = "1.0.0"
__all__ = [
    "WasteOptimizerAPI", "OptimizerConfig", "WasteBin", "Vehicle", "Depot",
    "Route", "Coordinates", "WasteType", "BinStatus", "VehicleType",
    "__version__",
]
