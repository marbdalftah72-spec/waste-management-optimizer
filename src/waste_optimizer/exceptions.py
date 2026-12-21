"""Structured exceptions for the Waste Management Optimizer."""


class WasteOptimizerError(Exception):
    """Base class for all domain errors."""


class ValidationError(WasteOptimizerError):
    """Raised when input data fails validation."""

    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


class NotFoundError(WasteOptimizerError):
    """Raised when a referenced entity does not exist."""


class DuplicateError(WasteOptimizerError):
    """Raised when registering an entity whose id already exists."""


class CapacityError(WasteOptimizerError):
    """Raised when a load exceeds vehicle or bin capacity."""


class RoutingError(WasteOptimizerError):
    """Raised when a feasible route cannot be constructed."""


class PersistenceError(WasteOptimizerError):
    """Raised when saving or loading state fails."""


class ConfigurationError(WasteOptimizerError):
    """Raised for invalid configuration values."""
