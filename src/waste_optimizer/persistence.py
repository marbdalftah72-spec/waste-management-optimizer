"""JSON persistence for the full optimizer state."""
import json
import os

from .exceptions import PersistenceError
from .models import WasteBin, Vehicle, Depot


def state_to_dict(bins, vehicles, depots, config=None):
    return {
        "version": 1,
        "bins": [b.to_dict() for b in bins],
        "vehicles": [v.to_dict() for v in vehicles],
        "depots": [d.to_dict() for d in depots],
        "config": config.to_dict() if config else None,
    }


def state_from_dict(data):
    try:
        bins = [WasteBin.from_dict(item) for item in data.get("bins", [])]
        vehicles = [Vehicle.from_dict(item) for item in data.get("vehicles", [])]
        depots = [Depot.from_dict(item) for item in data.get("depots", [])]
    except (KeyError, ValueError, TypeError) as exc:
        raise PersistenceError(f"invalid state data: {exc}") from exc
    return {"bins": bins, "vehicles": vehicles, "depots": depots,
            "config": data.get("config")}


def save_state(path, bins, vehicles, depots, config=None):
    data = state_to_dict(bins, vehicles, depots, config)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    try:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, sort_keys=True)
    except OSError as exc:
        raise PersistenceError(str(exc)) from exc
    return path


def load_state(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise PersistenceError(str(exc)) from exc
    return state_from_dict(data)
